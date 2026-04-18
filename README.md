# DEPS Unifier 

### Description
Unifier DEPS python service that send unification commands to plugins, store unification results and provide access to them.


## Requirements

* [Docker](https://www.docker.com/).
* [Docker Compose](https://docs.docker.com/compose/install/).
* [Poetry](https://python-poetry.org/) for Python package and environment management.


## Local development

### Getting started
Before we get started make sure you've updated all project dependencies:
```console
git submodule update --init --recursive
make install
```
Fill local environment variables `.env`. You can find reference in KB onboarding page to find required values.

Login to docker registry (default is `artifactory_host` and your epam creds)
Then you need to build project containers for development:
```console
make build
```

Apply db migrations:
```console
make migrate
```

Run project containers
```console
make run
```

### Useful commands

Get logs:
```console
make logs
```

Stop containers:
```console
make stop
```

Run ci tests:
```console
make ci
```

Format code:
```console
make format
```

List of all available commands are available by running

```console
make help
```

### Commit rules

* Use Jira task number in commits.
Example: "[322] do something"