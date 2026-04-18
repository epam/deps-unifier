from typing import Any, Optional

from deps_asb import ASBSettings
from deps_kafka import KafkaSettings
from deps_message_flow import MessagingDriverEnum
from deps_rabbitmq import RabbitMQTLSSettings
from pydantic import Field, ValidationInfo, field_validator
from pydantic_settings import BaseSettings

from deps_unifier.extras.settings import (
    AuthenticationSettings,
    DatabaseSettings,
    ServiceInfoSettings,
)


class Settings(BaseSettings):
    env: str = "development"
    version: str = "1.0"

    logger_level: str = Field("INFO", validation_alias="LOG_LEVEL")

    info: ServiceInfoSettings = ServiceInfoSettings()
    database: DatabaseSettings = DatabaseSettings()
    authentication: AuthenticationSettings = AuthenticationSettings()

    messaging_driver: MessagingDriverEnum = Field(MessagingDriverEnum.RABBITMQ, validation_alias="MESSAGING_DRIVER")
    messaging_driver_settings: Any = Field(None, validation_alias="MESSAGING_DRIVER_SETTINGS")
    message_broker_connection_string: str
    file_storage_url: Optional[str] = None

    documentation_enabled: bool = True
    instrumentation_enabled: bool = False

    container_document_extensions: set[str] = {"eml", "msg"}

    class Config:
        use_enum_values = True

    @field_validator("messaging_driver_settings")
    @classmethod
    def validate_messaging_driver_settings(cls, messaging_driver_settings: Any, info: ValidationInfo) -> Any:
        messaging_driver = info.data.get("messaging_driver")

        if not messaging_driver:
            raise ValueError("Invalid messaging driver")

        driver = MessagingDriverEnum(messaging_driver)
        if driver == MessagingDriverEnum.ASB:
            return ASBSettings()
        elif driver == MessagingDriverEnum.KAFKA:
            return KafkaSettings()
        elif driver == MessagingDriverEnum.RABBITMQ:
            return RabbitMQTLSSettings().model_dump()

        raise ValueError(f"Driver {driver} is not implemented")
