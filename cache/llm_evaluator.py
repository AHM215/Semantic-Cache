import getpass
import logging
import math
import os
from dataclasses import dataclass
from typing import Callable, Dict, List, Tuple

import pandas as pd
from langchain_core.language_models import BaseChatModel
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import Runnable
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.chat_models import ChatLiteLLM
from pydantic import BaseModel, Field
from tqdm.auto import tqdm
from cache.config import get_model_for_role

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


from dotenv import load_dotenv, find_dotenv                                  
def load_env():
    _ = load_dotenv(find_dotenv())

def set_openai_key():
    load_env()
    if not os.getenv("OPENAI_API_KEY"):
        api_key = getpass.getpass("Enter your OpenAI API key: ")
        os.environ["OPENAI_API_KEY"] = api_key


class SimilarityResult(BaseModel):
    reason: str = Field(description="Explanation of why the answer was True or False")
    is_similar: bool = Field(
        description="True if the sentences mean the same thing, False otherwise"
    )


def batch_iterable(iterable, batch_size):
    for i in range(0, len(iterable), batch_size):
        yield iterable[i : i + batch_size]


@dataclass(frozen=True)
class LLMEvaluationResult:
    resulting_items: List[SimilarityResult]

    @property
    def df(self):
        return pd.DataFrame([dict(it) for it in self.resulting_items])


DEFAULT_COMPARE_PROMPT_TEMPLATE = """
You are a helpful assistant that determines if two sentences mean the same thing.
You will be given two sentences and you will need to determine if they mean the same thing.
You will need to return a JSON object with the following fields:
- is_similar: True if the sentences mean the same thing, False otherwise
- reason: Explanation of why the answer was True or False
The two sentences are:
- sentence1: {sentence1}
- sentence2: {sentence2}
"""


class LLMEvaluator:
    @staticmethod
    def construct_with_gpt(prompt=DEFAULT_COMPARE_PROMPT_TEMPLATE):
        """
        Construct LLM evaluator using the configured evaluator model.
        
        Args:
            prompt: Prompt template for similarity evaluation
            
        Returns:
            LLMEvaluator: Configured evaluator instance
        """
        try:
            llm = get_model_for_role("evaluator_model")
            # Apply structured output for similarity evaluation
            llm_with_output = llm.with_structured_output(SimilarityResult)
            return LLMEvaluator(llm_with_output, prompt)
        except Exception as e:
            logger.error(f"Failed to initialize LLM evaluator: {e}")
            logger.warning(
                "Note: Some models may not support structured output. "
                "Ensure evaluator_model in llm.yaml uses a model with function calling support."
            )
            raise RuntimeError(
                "Could not load evaluator model from configuration. "
                "Please check llm.yaml and ensure evaluator_model is configured "
                "with a model that supports structured output."
            ) from e

    
    # def construct_with_gpt(
    #     prompt=DEFAULT_COMPARE_PROMPT_TEMPLATE, model="gpt-4.1-mini"
    # ):
    #     llm = ChatOpenAI(model=model)
    #     return LLMEvaluator(llm, prompt)


    
    @staticmethod
    def construct_with_gemini(
        prompt=DEFAULT_COMPARE_PROMPT_TEMPLATE, model="gemini-2.5-flash"
    ):
        llm = ChatGoogleGenerativeAI(model=model, temperature=0).with_structured_output(SimilarityResult)
        return LLMEvaluator(llm, prompt)

    def __init__(self, llm: BaseChatModel, prompt: str):
        prompt = PromptTemplate(
            template=prompt,
            input_variables=["sentence1", "sentence2"],
        )
        # IMPORTANT: do NOT bind tools when using structured output
        self.prompt = prompt
        self.chain: Runnable = prompt | llm

        
    # def construct_with_gemini(
    #     prompt=DEFAULT_COMPARE_PROMPT_TEMPLATE, model="gemini-2.5-flash"
    # ):
    #     llm = ChatGoogleGenerativeAI(model=model, temperature=0)
    #     return LLMEvaluator(llm, prompt)

    # def __init__(self, llm: BaseChatModel, prompt: str):
    #     prompt = PromptTemplate(template=prompt, input_variables=["sentence1", "sentence2"])
    #     # IMPORTANT: no bind_tools here; llm already returns SimilarityResult
    #     self.prompt = prompt
    #     self.chain: Runnable = prompt | llm
    
    # def __init__(self, llm: BaseChatModel, prompt: str):
    #     prompt = PromptTemplate(
    #         template=prompt,
    #         input_variables=["sentence1", "sentence2"],
    #     )
    #     llm = llm.bind_tools([SimilarityResult])

    #     self.prompt = prompt
    #     self.chain: Runnable = prompt | llm

    # def predict(
    #     self,
    #     dataset: List[Tuple[str, str]],
    #     batch_size: int,
    #     show_progress: bool = True,
    # ) -> LLMEvaluationResult:
    #     all_results = []
    #     dataset = list(dataset)
    #     num_batches = math.ceil(len(dataset) / batch_size)
    #     for batch in tqdm(
    #         batch_iterable(dataset, batch_size),
    #         total=num_batches,
    #         disable=not show_progress,
    #     ):
    #         batch = [{"sentence1": s1, "sentence2": s2} for s1, s2 in batch]
    #         try:
    #             results = self.chain.batch(batch)
    #             all_results.extend(results)
    #         except Exception as e:
    #             logger.error(f"Error in batch: {e}")
    #             all_results.extend([[e] * len(batch)])
    #     return LLMEvaluationResult(
    #         [
    #             SimilarityResult.model_validate(res.tool_calls[0]["args"])
    #             for res in all_results
    #         ]
    #     )



    def predict(
        self,
        dataset: List[Tuple[str, str]],
        batch_size: int,
        show_progress: bool = True,
    ) -> LLMEvaluationResult:
        all_results = []
        dataset = list(dataset)
        num_batches = math.ceil(len(dataset) / batch_size)
    
        for batch in tqdm(
            batch_iterable(dataset, batch_size),
            total=num_batches,
            disable=not show_progress,
        ):
            batch_payload = [{"sentence1": s1, "sentence2": s2} for s1, s2 in batch]
            try:
                batch_results = self.chain.batch(batch_payload)
                # Ensure we have a list of SimilarityResult (some providers may return dicts)
                for r in batch_results:
                    if isinstance(r, SimilarityResult):
                        all_results.append(r)
                    else:
                        all_results.append(SimilarityResult.model_validate(r))
            except Exception as e:
                logger.error(f"Error in batch: {e}")
                # Optional: append a default negative result instead of raising
                for _ in batch_payload:
                    all_results.append(SimilarityResult(is_similar=False, reason=str(e)))
    
        return LLMEvaluationResult(all_results)





        
    def create_reranker(self, batch_size: int = 5) -> "LLMReranker":
        return LLMReranker(self, batch_size=batch_size)


class LLMReranker:
    def __init__(self, llm_evaluator: LLMEvaluator, batch_size: int = 5, threshold: float = 0.8):
        self.llm_evaluator = llm_evaluator
        self.batch_size = batch_size
        self.threshold = threshold

    def __call__(self, query: str, candidates: List[Dict]):
        if not candidates:
            return []

        # Prepare query-prompt pairs for LLM validation
        validation_pairs = []
        for candidate in candidates:
            prompt = candidate.get("prompt", "")
            validation_pairs.append((query, prompt))

        # Get LLM validation results
        llm_result = self.llm_evaluator.predict(
            validation_pairs, batch_size=self.batch_size, show_progress=False
        )

        # Filter and enrich candidates based on LLM validation
        # LLM evaluator uses binary is_similar, so threshold is primarily for future extensions
        validated_candidates = []
        filtered_count = 0
        
        for candidate, validation in zip(candidates, llm_result.resulting_items):
            if validation.is_similar:
                # Convert is_similar to a score for consistency
                score = 1.0 if validation.is_similar else 0.0
                
                # Apply threshold (though LLM binary validation typically passes)
                if score >= self.threshold:
                    validated_candidates.append({
                        **candidate,
                        "reranker_type": "llm",
                        "reranker_score": score,
                        "reranker_distance": 1.0 - score,
                        "reranker_reason": validation.reason,
                    })
                else:
                    filtered_count += 1
                    logger.debug(
                        f"Filtered candidate (score {score:.3f} < threshold {self.threshold}): "
                        f"'{candidate.get('prompt', '')[:40]}...'"
                    )
            else:
                filtered_count += 1
        
        if filtered_count > 0:
            logger.info(
                f"Filtered {filtered_count} candidates "
                f"(not similar or below threshold {self.threshold})"
            )
        
        return validated_candidates
