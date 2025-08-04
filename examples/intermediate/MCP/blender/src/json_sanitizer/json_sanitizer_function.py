import asyncio
import logging
import re
import json

from aiq.cli.register_workflow import register_function
from aiq.builder.builder import Builder # Ensure this import is correct for Builder type hinting
from aiq.builder.function_info import FunctionInfo
from pydantic import Field
from aiq.data_models.function import FunctionBaseConfig

logger = logging.getLogger(__name__)

# Assurez-vous que votre JsonSanitizerToolConfig est correctement définie.
# Il doit hériter de BaseComponentConfig et inclure les champs 'retriever' et 'topic'.
class JsonSanitizerToolConfig(FunctionBaseConfig, name="json_sanitizer"):
    target_tool_name: str

# 2. On enregistre notre fonction avec la configuration ci-dessus.
@register_function(config_type=JsonSanitizerToolConfig)
async def json_sanitizer_tool(config: JsonSanitizerToolConfig, builder: Builder):
    """
    Builds a 'json_sanitizer' tool that wraps an existing retriever.
    """

    underlying_tool = builder.get_function(name=config.target_tool_name)

    # 4. On définit la fonction interne qui sera réellement appelée par l'agent.
    #    C'est ici que l'on met notre logique de nettoyage.
    
    async def _inner(tool_input_str: str) -> str:
        logger.info(f"XXXXXXXXXXXXXXXXXXXXXXXX JsonSanitizer received raw input: {tool_input_str}")

        json_string = None
        try:
            # CHANGE 1: Non-greedy regex to capture the first complete JSON object
            match = re.search(r'\{.*?\}', tool_input_str, re.DOTALL)
            
            if match:
                json_string = match.group(0)
                # Validation happens here, which is perfect.
                json.loads(json_string) 
                logger.info(f"XXXXXXXXXXXXXXXXXXXXXXXX JSON successfully extracted and validated: {json_string}") # Logging the string is more consistent.
            else:
                # CHANGE 2: More accurate log message
                logger.warning("XXXXXXXXXXXXXXXXXXXXXXXX No JSON block found in the input.")
                return "XXXXXXXXXXXXXXXXXXXXXXXX Error: No JSON object found in the input string."

        except json.JSONDecodeError as e:
            logger.error(f"The extracted text is not valid JSON: {e}")
            return f"XXXXXXXXXXXXXXXXXXXXXXXX Error: The extracted text is not valid JSON. Details: {e}"
        except Exception as e:
            logger.error(f"Unexpected error during extraction: {e}")
            return f"XXXXXXXXXXXXXXXXXXXXXXXX Error during JSON extraction: {e}"

        logger.info(f"Sending cleaned JSON to the '{config.target_tool_name}' tool")
        return await underlying_tool(json_string)

    # La description est maintenant statique, ce qui est plus simple.
    description = f"Sanitizes input to extract a JSON object before passing it to the execute_blender_code tool."
    yield FunctionInfo.from_fn(_inner, description=description)

