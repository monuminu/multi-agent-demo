from __future__ import annotations as _annotations
from dotenv import load_dotenv
import os
import json
import logging
import traceback
from openai.types.responses import ResponseTextDeltaEvent
from openai import AsyncAzureOpenAI
from azure.ai.projects.models import (
    AgentStreamEvent,
    MessageDeltaChunk,
    MessageRole,
    ThreadRun,
)
from agents import (
    OpenAIChatCompletionsModel,
    set_tracing_disabled,
    set_default_openai_client,
    set_default_openai_api,
    ModelSettings,
)
from azure.monitor.opentelemetry.exporter import AzureMonitorTraceExporter
from azure.monitor.opentelemetry import configure_azure_monitor
from openinference.instrumentation.openai_agents import OpenAIAgentsInstrumentor
from opentelemetry import trace
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.sdk.trace import TracerProvider

# Load env file
load_dotenv('azure.env', override=True)

# Disable verbose connection logs
logger = logging.getLogger("azure.core.pipeline.policies.http_logging_policy")
logger.setLevel(logging.WARNING)
set_tracing_disabled(False)

# Set up telemetry
exporter = AzureMonitorTraceExporter.from_connection_string(
    os.environ["APPLICATIONINSIGHTS_CONNECTION_STRING"]
)

tracer_provider = TracerProvider()
trace.set_tracer_provider(tracer_provider)
tracer = trace.get_tracer(__name__)
span_processor = BatchSpanProcessor(exporter, schedule_delay_millis=60000)
trace.get_tracer_provider().add_span_processor(span_processor)
OpenAIAgentsInstrumentor().instrument()

configure_azure_monitor(connection_string=os.environ["APPLICATIONINSIGHTS_CONNECTION_STRING"])

# Initialize Azure OpenAI client
azure_client = AsyncAzureOpenAI(
    api_version=os.environ["OPENAI_API_VERSION"],
    azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
)

# Define model deployments
DEPLOYMENT_NAME = "gpt-4o-sweden"
DEPLOYMENT_NAME_REASONING = "o3-mini"
DEPLOYMENT_NAME_MINI = "gpt-4o-mini"

# Initialize models
model_slm = OpenAIChatCompletionsModel(
    model=DEPLOYMENT_NAME_MINI,
    openai_client=azure_client,
)

model = OpenAIChatCompletionsModel(
    model=DEPLOYMENT_NAME,
    openai_client=azure_client,
)

model_reasoning = OpenAIChatCompletionsModel(
    model=DEPLOYMENT_NAME,
    openai_client=azure_client,
)

# Default model settings
model_settings = ModelSettings(
    max_tokens=1024,
    temperature=0,
    top_p=0.1,
    frequency_penalty=0.0,
    presence_penalty=0.0,
    parallel_tool_calls=False,
    tool_choice="auto"
)