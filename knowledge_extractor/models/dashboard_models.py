from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field, validator

class Provider(str, Enum):
    openai = "openai"
    google = "google"

class OpenAIModel(str, Enum):
    gpt_5 = "gpt-5"
    gpt_4o = "gpt-4o"
    gpt_4o_mini = "gpt-4o-mini"
    gpt_4_1 = "gpt-4.1"
    gpt_4_1_mini = "gpt-4.1-mini"
    o4_mini = "o4-mini"

class GoogleModel(str, Enum):
    gemini_2_5_pro = "gemini-2.5-pro"
    gemini_2_5_flash = "gemini-2.5-flash"

# Model validation mapping
PROVIDER_MODELS = {
    Provider.openai: [model.value for model in OpenAIModel],
    Provider.google: [model.value for model in GoogleModel]
}

class SearchInputRequest(BaseModel):
    topic: str
    keyword: str

class AnalyzeInputRequest(BaseModel):
    text: list[str]
    provider: Optional[Provider] = Provider.openai
    model: Optional[str] = None
    
    @validator("model")
    def validate_model_for_provider(cls, v, values):
        """Validate that the model is compatible with the provider."""
        if v is not None:
            provider = values.get("provider", Provider.openai)
            if not (v in PROVIDER_MODELS.get(provider, [])):
                valid_models = PROVIDER_MODELS.get(provider, [])
                raise ValueError(f"Model '{v}' is not valid for provider '{provider}'. Valid models: {valid_models}")
        return v
    
    def get_model(self) -> str:
        """Get the model to use, with fallback to provider default."""
        if self.model:
            return self.model
        
        # Return default model based on provider
        if self.provider == Provider.google:
            return GoogleModel.gemini_2_5_flash.value
        else:
            return OpenAIModel.gpt_4o_mini.value

class SearchInputResponse(BaseModel):
    status: str
    message: str
    data: dict

class AnalyzeInputResponse(BaseModel):
    status: str
    message: str
    data: dict

