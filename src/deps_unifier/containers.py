from typing import Any, Dict, Optional, Type, Union

from dependency_injector import containers, providers, resources
from deps_asb import ASBClient, ASBConsumer, ASBProducer
from deps_kafka import KafkaClient, KafkaConsumer, KafkaProducer
from deps_message_flow import MessagingDriverEnum
from deps_message_flow.commands.producer import CommandProducer
from deps_message_flow.events.publisher import DomainEventPublisher
from deps_message_flow.messaging.consumer import IMessageConsumer
from deps_message_flow.messaging.producer import IMessageProducer
from deps_object_storage import ObjectStorage, make_object_storage
from deps_rabbitmq import RabbitMQClient, RabbitMQConsumer, RabbitMQProducer
from deps_unified_data import ICellRepository

from deps_unifier.application import (  # type: ignore
    CellService,
    DocumentTypeService,
    UnificationService,
    UnifiedDataService,
)
from deps_unifier.constants import PROJECT_NAME
from deps_unifier.domain.interfaces import (  # type: ignore
    IDocumentTypeRepository,
    IUnificationService,
)
from deps_unifier.extras.auth.api_key import APIKeyAuthService
from deps_unifier.extras.auth.deps_auth import DepsAuthService
from deps_unifier.extras.auth.deps_jwt import JWTAuthService
from deps_unifier.extras.datasource import Database
from deps_unifier.infrastructure.repositories import (
    CellRepository,
    DocumentTypeRepository,
    UnifiedDataRepository,
)
from deps_unifier.messaging.dispatcher import make_message_dispatcher

MessagingClient = Union[ASBClient, KafkaClient, RabbitMQClient]


class MessageBrokerResource(resources.Resource):
    def init(
        self,
        driver_type: str,
        expected_driver: str,
        client: Type[MessagingClient],
        message_connection_string: str,
        **kwargs: Dict[str, Any],
    ) -> Optional[MessagingClient]:
        return client(message_connection_string, **kwargs) if driver_type == expected_driver else None

    def shutdown(self, resource: Optional[MessagingClient]) -> None:
        if resource:
            resource.close()


class MessageBrokers(containers.DeclarativeContainer):
    config = providers.Configuration()
    messaging_driver_settings = providers.Dependency(instance_of=object)

    broker_client: providers.Provider[MessagingClient] = providers.Selector(
        config.messaging_driver,
        asb=providers.Resource(
            MessageBrokerResource,
            driver_type=MessagingDriverEnum.ASB.value,
            expected_driver=config.messaging_driver,
            client=ASBClient,
            message_connection_string=config.message_broker_connection_string,
            asb_settings=messaging_driver_settings,
        ),
        kafka=providers.Resource(
            MessageBrokerResource,
            driver_type=MessagingDriverEnum.KAFKA.value,
            expected_driver=config.messaging_driver,
            client=KafkaClient,
            message_connection_string=config.message_broker_connection_string,
            settings=messaging_driver_settings,
        ),
        rabbitmq=providers.Resource(
            MessageBrokerResource,
            driver_type=MessagingDriverEnum.RABBITMQ.value,
            expected_driver=config.messaging_driver,
            client=RabbitMQClient,
            message_connection_string=config.message_broker_connection_string,
            settings=messaging_driver_settings,
        ),
    )


class Messaging(containers.DeclarativeContainer):
    config = providers.Configuration()
    message_brokers = providers.DependenciesContainer()

    producer: providers.Provider[IMessageProducer] = providers.Selector(
        config.messaging_driver,
        asb=providers.Singleton(
            ASBProducer,
            client=message_brokers.broker_client,
            topic_name=config.messaging_driver_settings.topic_name,
        ),
        kafka=providers.Singleton(
            KafkaProducer,
            client=message_brokers.broker_client,
        ),
        rabbitmq=providers.Singleton(
            RabbitMQProducer,
            client=message_brokers.broker_client,
        ),
    )
    consumer: providers.Provider[IMessageConsumer] = providers.Selector(
        config.messaging_driver,
        asb=providers.Singleton(
            ASBConsumer,
            client=message_brokers.broker_client,
            topic_name=config.messaging_driver_settings.topic_name,
            custom_subscription_name=PROJECT_NAME,
        ),
        kafka=providers.Singleton(
            KafkaConsumer,
            client=message_brokers.broker_client,
        ),
        rabbitmq=providers.Singleton(
            RabbitMQConsumer,
            client=message_brokers.broker_client,
        ),
    )


class Core(containers.DeclarativeContainer):
    config = providers.Configuration()
    build_info: providers.Provider[Dict] = providers.Dict(
        {
            "build_tag": config.info.tag,
            "build_date": config.info.date,
            "commit_hash": config.info.hash,
        },
    )


class Datasources(containers.DeclarativeContainer):
    config = providers.Configuration()

    postgres_datasource: providers.Provider[Database] = providers.Singleton(
        Database,
        username=config.database.user,
        password=config.database.password,
        host=config.database.host,
        port=config.database.port,
        database=config.database.db,
        dialect=config.database.dialect,
        driver=config.database.driver,
        require_secure_transport=config.database.require_secure_transport,
        sslkey=config.database.ssl.key,
        sslcert=config.database.ssl.cert,
        sslrootcert=config.database.ssl.rootcert,
        sslmode=config.database.ssl.mode,
        pool_size=config.database.pool_size,
    )
    storage_client: providers.Provider[ObjectStorage] = providers.Singleton(make_object_storage)


class Repositories(containers.DeclarativeContainer):
    datasources = providers.DependenciesContainer()

    document_type: providers.Factory[IDocumentTypeRepository] = providers.Factory(
        DocumentTypeRepository,
        database=datasources.postgres_datasource,
    )
    unified_data: providers.Singleton[UnifiedDataRepository] = providers.Singleton(
        UnifiedDataRepository,
        storage_client=datasources.storage_client,
        database=datasources.postgres_datasource,
    )
    cell: providers.Singleton[ICellRepository] = providers.Singleton(
        CellRepository,
        database=datasources.postgres_datasource,
    )


class Containers(containers.DeclarativeContainer):
    config = providers.Configuration()
    messaging_driver_settings = providers.Dependency(instance_of=object)

    datasources: providers.Container[Datasources] = providers.Container(
        Datasources,
        config=config,
    )

    core: providers.Container[Core] = providers.Container(Core, config=config)

    message_brokers: providers.Container[MessageBrokers] = providers.Container(
        MessageBrokers,
        config=config,
        messaging_driver_settings=messaging_driver_settings,
    )

    messaging: providers.Container[Messaging] = providers.Container(
        Messaging,
        config=config,
        message_brokers=message_brokers,
    )

    jwt_auth_service: providers.Singleton[JWTAuthService] = providers.Singleton(
        JWTAuthService,
        config.authentication.certs_endpoint,
        config.authentication.encryption_algorithm,
        config.authentication.verify_ssl,
    )

    api_key_auth_service: providers.Singleton[APIKeyAuthService] = providers.Singleton(
        APIKeyAuthService,
        config.authentication.api_key,
    )

    deps_auth_service: providers.Singleton[DepsAuthService] = providers.Singleton(
        DepsAuthService,
        jwt_auth_service,
    )

    domain_event_publisher: providers.Singleton[DomainEventPublisher] = providers.Singleton(
        DomainEventPublisher,
        messaging.producer,
    )

    command_producer: providers.Singleton[CommandProducer] = providers.Singleton(
        CommandProducer,
        messaging.producer,
    )

    message_dispatcher: providers.Singleton[IMessageConsumer] = providers.Singleton(
        make_message_dispatcher,
        messaging.consumer,
        messaging.producer,
    )

    repositories: providers.Container[Repositories] = providers.Container(
        Repositories,
        datasources=datasources,
    )
    unification_service: providers.Singleton[IUnificationService] = providers.Singleton(
        UnificationService,
        container_document_extensions=config.container_document_extensions,
        command_producer=command_producer,
        document_type_repository=repositories.document_type,
    )
    document_type_service: providers.Singleton[DocumentTypeService] = providers.Singleton(
        DocumentTypeService,
        command_producer=command_producer,
        document_type_repository=repositories.document_type,
    )
    unified_data_service: providers.Singleton[UnifiedDataService] = providers.Singleton(
        UnifiedDataService,
        unified_data_repository=repositories.unified_data,
        command_producer=command_producer,
        domain_event_publisher=domain_event_publisher,
    )
    cell_service: providers.Singleton[CellService] = providers.Singleton(
        CellService,
        cell_repository=repositories.cell,
        unified_data_repository=repositories.unified_data,
    )
