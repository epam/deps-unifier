from random import randint, uniform
from uuid import uuid4

import pytest
from deps_unified_data.model import *
from fastapi import FastAPI
from pytest_factoryboy import register
from starlette.testclient import TestClient

from deps_unifier.domain.model.document_type_factory import DocumentTypeFactory
from deps_unifier.entrypoint import create_fastapi
from tests.factories import ImageFactory, PreprocessedImagesFactory


@pytest.fixture(scope="session")
def app() -> FastAPI:
    fastapi_app = create_fastapi()

    yield fastapi_app


@pytest.fixture
def client(app):
    with TestClient(app) as client:
        yield client


@pytest.fixture(scope="session")
def app_containers(app):
    return app.containers


@pytest.fixture
def containers(app_containers):
    app_containers.reset_singletons()
    return app_containers


@pytest.fixture
def repositories(containers):
    return containers.repositories


@pytest.fixture
def test_id():
    return uuid4().hex


@pytest.fixture
def test_tenant():
    return "Green eye"


@pytest.fixture
def test_command_channel():
    return None


@pytest.fixture
def test_document_type(test_id, test_tenant):
    return DocumentTypeFactory.create(test_id, test_tenant)


@pytest.fixture
def document_id():
    return uuid4().hex


@pytest.fixture
def unified_data(
    document_id,
    coordinates,
    test_content,
    test_confidence,
    bbox,
    test_applied_transformation_name,
    test_args,
    test_kwargs,
):
    udata = UnifiedDataFactory.make_unified_data(document_id)
    (udata.table_builder.for_page(randint(0, 100)).with_name(uuid4().hex).with_coordinates(bbox).build())
    (
        udata.positonal_text_builder.for_page(randint(0, 100))
        .with_wordboxes([(test_content, test_confidence, bbox)])
        .from_image(uuid4().hex)
        .build()
    )
    image = (
        udata.image_builder.for_page(randint(0, 100))
        .with_blob(uuid4().hex)
        .with_shape(randint(0, 100), randint(0, 100))
        .build()
    )
    (
        udata.image_builder.from_image(image)
        .with_blob(uuid4().hex)
        .with_shape(randint(0, 100), randint(0, 100))
        .with_applied_transformation(test_applied_transformation_name, test_args, test_kwargs)
        .build()
    )
    return udata


@pytest.fixture
def coordinates():
    return uniform(0.0, 0.7), uniform(0.0, 0.7), uniform(0.0, 0.25), uniform(0.0, 0.25)


@pytest.fixture
def bbox(coordinates):
    return Bbox(*coordinates)


@pytest.fixture
def test_args():
    return (uuid4().hex,)


@pytest.fixture
def test_kwargs():
    return {uuid4().hex: uuid4().hex}


@pytest.fixture
def test_applied_transformation_name():
    return uuid4().hex


@pytest.fixture
def test_content():
    return uuid4().hex


@pytest.fixture
def test_confidence():
    return uniform(0.0, 1.0)


@pytest.fixture
def word(test_content, test_confidence):
    return Word(test_content, test_confidence)


@pytest.fixture
def wordbox(word, bbox):
    return WordBox.with_bbox(word, bbox)


@pytest.fixture
def cell_coordinates():
    return CellCoordinates(
        randint(1, 100),
        randint(1, 100),
        randint(1, 100),
        randint(1, 100),
    )


@pytest.fixture(scope="function", autouse=True)
def command_producer(containers, mocker):
    containers.command_producer.override(mocker.Mock(containers.command_producer.cls))
    yield containers.command_producer()
    containers.command_producer.reset_override()


@pytest.fixture(scope="function", autouse=True)
def domain_event_publisher(containers, mocker):
    containers.domain_event_publisher.override(mocker.Mock(containers.domain_event_publisher.cls))
    yield containers.domain_event_publisher()
    containers.domain_event_publisher.reset_override()


register(ImageFactory)
register(PreprocessedImagesFactory)
