"""LLM client for GraphRAG - supports Groq and OpenRouter."""
from typing import List, Dict, Any, Optional
from groq import Groq
from openai import OpenAI
from loguru import logger
from config import settings
import json


class LLMClient:
    """Client for interacting with LLM providers (Groq or OpenRouter)."""

    def __init__(self):
        """Initialize LLM client based on configured provider."""
        self.provider = settings.llm_provider.lower()

        if self.provider == "openrouter":
            # Initialize OpenRouter using OpenAI-compatible API
            if not settings.openrouter_api_key:
                raise ValueError("OpenRouter API key is required when using openrouter provider")

            self.client = OpenAI(
                api_key=settings.openrouter_api_key,
                base_url=settings.openrouter_base_url
            )
            self.model = settings.openrouter_model
            logger.info(f"OpenRouter LLM client initialized with model: {self.model}")

        elif self.provider == "groq":
            # Initialize Groq
            if not settings.groq_api_key:
                raise ValueError("Groq API key is required when using groq provider")

            self.client = Groq(api_key=settings.groq_api_key)
            self.model = settings.groq_model
            logger.info(f"Groq LLM client initialized with model: {self.model}")

        else:
            raise ValueError(f"Unsupported LLM provider: {self.provider}. Choose 'groq' or 'openrouter'")

    def generate_completion(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
    ) -> str:
        """Generate a completion from the LLM."""
        try:
            messages = []

            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})

            messages.append({"role": "user", "content": prompt})

            response = self.client.chat.completions.create(
                model=self.model, messages=messages, temperature=temperature, max_tokens=max_tokens
            )

            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"Error generating completion: {e}")
            return ""

    def extract_entities(self, text: str) -> List[Dict[str, Any]]:
        """Extract entities from text using LLM."""
        system_prompt = """You are an expert at extracting entities from text.
Extract entities such as people, organizations, locations, concepts, and other named entities.
Return the result as a JSON array with objects containing 'name', 'type', and 'description' fields."""

        prompt = f"""Extract all important entities from the following text:

{text}

Return a JSON array of entities in this format:
[
  {{"name": "Entity Name", "type": "PERSON|ORGANIZATION|LOCATION|CONCEPT|OTHER", "description": "brief description"}},
  ...
]

Only return the JSON array, nothing else."""

        try:
            response = self.generate_completion(prompt, system_prompt=system_prompt, temperature=0.3)

            # Try to parse JSON
            # Find the JSON array in the response
            start_idx = response.find("[")
            end_idx = response.rfind("]") + 1

            if start_idx != -1 and end_idx > start_idx:
                json_str = response[start_idx:end_idx]
                entities = json.loads(json_str)
                logger.debug(f"Extracted {len(entities)} entities")
                return entities
            else:
                logger.warning("No JSON array found in response")
                return []
        except Exception as e:
            logger.error(f"Error extracting entities: {e}")
            return []

    def extract_relationships(self, text: str, entities: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Extract relationships between entities."""
        system_prompt = """You are an expert at identifying relationships between entities.
Analyze the text and identify meaningful relationships between the provided entities.
Return the result as a JSON array."""

        entity_names = [e["name"] for e in entities]

        prompt = f"""Given these entities: {', '.join(entity_names)}

Analyze the following text and extract relationships between these entities:

{text}

Return a JSON array of relationships in this format:
[
  {{"source": "Entity1", "target": "Entity2", "relation": "relationship_type", "description": "brief description"}},
  ...
]

Only return the JSON array, nothing else."""

        try:
            response = self.generate_completion(prompt, system_prompt=system_prompt, temperature=0.3)

            # Find and parse JSON
            start_idx = response.find("[")
            end_idx = response.rfind("]") + 1

            if start_idx != -1 and end_idx > start_idx:
                json_str = response[start_idx:end_idx]
                relationships = json.loads(json_str)
                logger.debug(f"Extracted {len(relationships)} relationships")
                return relationships
            else:
                logger.warning("No JSON array found in response")
                return []
        except Exception as e:
            logger.error(f"Error extracting relationships: {e}")
            return []

    def generate_answer(
        self, question: str, context: str, entities: Optional[List[Dict[str, Any]]] = None
    ) -> str:
        """Generate an answer based on question and context."""
        system_prompt = """You are a helpful AI assistant that answers questions based on the provided context.
Use the context and entity information to provide accurate, detailed answers.
If you cannot answer based on the context, say so clearly."""

        entity_info = ""
        if entities:
            entity_info = "\n\nRelevant entities:\n"
            for entity in entities:
                entity_info += f"- {entity.get('name', 'Unknown')}: {entity.get('description', 'No description')}\n"

        prompt = f"""Question: {question}

Context:
{context}
{entity_info}

Please provide a comprehensive answer based on the context and entities above."""

        try:
            answer = self.generate_completion(prompt, system_prompt=system_prompt, temperature=0.5, max_tokens=1024)
            return answer
        except Exception as e:
            logger.error(f"Error generating answer: {e}")
            return "I encountered an error while generating the answer."

    def summarize_text(self, text: str, max_length: int = 200) -> str:
        """Summarize a piece of text."""
        system_prompt = "You are an expert at creating concise, informative summaries."

        prompt = f"""Summarize the following text in approximately {max_length} words:

{text}

Provide a clear, concise summary that captures the main points."""

        try:
            summary = self.generate_completion(prompt, system_prompt=system_prompt, temperature=0.5, max_tokens=512)
            return summary
        except Exception as e:
            logger.error(f"Error summarizing text: {e}")
            return ""

    def classify_text(self, text: str, categories: List[str]) -> str:
        """Classify text into one of the given categories."""
        system_prompt = "You are an expert at text classification."

        prompt = f"""Classify the following text into one of these categories: {', '.join(categories)}

Text: {text}

Return only the category name, nothing else."""

        try:
            category = self.generate_completion(
                prompt, system_prompt=system_prompt, temperature=0.1, max_tokens=50
            )
            return category.strip()
        except Exception as e:
            logger.error(f"Error classifying text: {e}")
            return categories[0] if categories else "unknown"

    def generate_query_expansion(self, query: str, num_expansions: int = 3) -> List[str]:
        """Generate alternative phrasings of a query for better retrieval."""
        system_prompt = "You are an expert at query reformulation and expansion."

        prompt = f"""Generate {num_expansions} alternative phrasings of this query that capture the same intent:

Query: {query}

Return only the alternative queries, one per line, without numbering or additional text."""

        try:
            response = self.generate_completion(
                prompt, system_prompt=system_prompt, temperature=0.7, max_tokens=256
            )
            expansions = [line.strip() for line in response.split("\n") if line.strip()]
            return expansions[:num_expansions]
        except Exception as e:
            logger.error(f"Error generating query expansions: {e}")
            return [query]

    def extract_keywords(self, text: str, max_keywords: int = 10) -> List[str]:
        """Extract important keywords from text."""
        system_prompt = "You are an expert at keyword extraction."

        prompt = f"""Extract up to {max_keywords} important keywords or key phrases from this text:

{text}

Return only the keywords, separated by commas, nothing else."""

        try:
            response = self.generate_completion(
                prompt, system_prompt=system_prompt, temperature=0.3, max_tokens=256
            )
            keywords = [kw.strip() for kw in response.split(",") if kw.strip()]
            return keywords[:max_keywords]
        except Exception as e:
            logger.error(f"Error extracting keywords: {e}")
            return []
