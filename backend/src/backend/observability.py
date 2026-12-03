import os
 
import logfire
from dotenv import load_dotenv
from logfire import VariablesOptions
 
 
def setup_logfire() -> None:
    """
    Configures Logfire once for the whole app.
    Sends telemetry if LOGFIRE_TOKEN is set and enables managed variables (prompts).
    Instruments system metrics, pydantic-ai and httpx (calls to Nominatim and MCF's API).
    """
    logfire.configure(
        service_name="mcf-bot-backend",
        environment=os.getenv("LOGFIRE_ENVIRONMENT", "local"),
        api_key=os.environ["LOGFIRE_PROMPTS"],  # requires project:read_variables
        variables=VariablesOptions(),
        send_to_logfire="if-token-present",
    )
    logfire.instrument_system_metrics()
    logfire.instrument_pydantic_ai()
    logfire.instrument_httpx()
 
 
if __name__ == "__main__":
    load_dotenv()
    setup_logfire()
    logfire.info("hello from mcf bot")