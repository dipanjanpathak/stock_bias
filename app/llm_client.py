# llm_client.py




"""
==========================================================
LLM CLIENT

Single gateway for all OpenAI requests.

Used by:

    bias_llm.py
    entry_llm.py

==========================================================
"""

import json
import logging
from typing import Dict, Any

from openai import OpenAI

from config import (
    OPENAI_API_KEY,
    LLM_MODEL,
    LLM_TEMPERATURE,
    MAX_TOKENS,
)

# --------------------------------------------------------
# Logger
# --------------------------------------------------------

logger = logging.getLogger(__name__)

# --------------------------------------------------------
# OpenAI Client
# --------------------------------------------------------

client = OpenAI(api_key=OPENAI_API_KEY)

# --------------------------------------------------------
# JSON Extractor
# --------------------------------------------------------

def extract_json(text: str) -> Dict[str, Any]:
    """
    Extract JSON from model response.
    """

    text = text.strip()

    if text.startswith("```json"):
        text = text.replace("```json", "")
        text = text.replace("```", "")

    elif text.startswith("```"):
        text = text.replace("```", "")

    text = text.strip()

    return json.loads(text)


# --------------------------------------------------------
# Chat Completion
# --------------------------------------------------------

def chat(
    system_prompt: str,
    user_prompt: str
) -> Dict[str, Any]:
    """
    Send prompt to GPT and return parsed JSON.
    """

    response = client.chat.completions.create(

        model=LLM_MODEL,

        temperature=LLM_TEMPERATURE,

        max_tokens=MAX_TOKENS,

        response_format={
            "type": "json_object"
        },

        messages=[

            {
                "role": "system",
                "content": system_prompt
            },

            {
                "role": "user",
                "content": user_prompt
            }

        ]

    )

    text = response.choices[0].message.content

    logger.info("LLM Response Received")

    return extract_json(text)


# --------------------------------------------------------
# Safe Chat
# --------------------------------------------------------

def safe_chat(
    system_prompt: str,
    user_prompt: str
):
    """
    Wrapper with retry-ready structure.
    """

    try:

        return chat(
            system_prompt,
            user_prompt
        )

    except Exception as e:

        logger.exception(e)

        return {

            "success": False,

            "error": str(e)

        }