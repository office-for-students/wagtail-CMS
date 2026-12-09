# DiscoverUni

[![Build Status](https://dev.azure.com/ofsbeta/discoverUni/_apis/build/status/dev/dev-wagtail-cms?branchName=develop&label=Dev%20build%20status)](https://dev.azure.com/ofsbeta/discoverUni/_build/latest?definitionId=9&branchName=develop)
[![Build Status](https://dev.azure.com/ofsbeta/discoverUni/_apis/build/status/pre-prod/pp-wagtail-cms?label=Pre%20prod%20build%20status)](https://dev.azure.com/ofsbeta/discoverUni/_build/latest?definitionId=11)
[![Build Status](https://dev.azure.com/ofsbeta/discoverUni/_apis/build/status/prod/prod-wagtail-cms?branchName=master&label=Prod%20build%20status)](https://dev.azure.com/ofsbeta/discoverUni/_build/latest?definitionId=12&branchName=master)

# Table of Contents

...

## Tech stack

This application is based on the Wagtail CMS.
It utilises:

- Wagtail CMS (v8.0)
- Python (v3.14) / Django framework (v6.1.1)
- PostgreSQL
- Azure Blob Storage (for media and JSON files)
- Azure Communication Services (for email)
- jQuery
- SASS

## Rollout

### LIVE

The following command will need to be run to make the codebase work in LIVE:

```
$ cp docker-compose.yml.example docker-compose.yml
```

## Environment variables

| Variable                              | Default                    | Description                                                    |
|---------------------------------------|----------------------------|----------------------------------------------------------------|
| DEBUG                                 | False                      | Enable/disable debug mode                                      |
| LOCAL                                 | False                      | Tells the site to use external API or mocks/sqlite             |
| ROOT_DOMAIN                           | http://localhost:3000      | The root domain of the application                             |
| ALLOWED_HOSTS                         | []                         | JSON list of allowed hosts                                     |
| CSRF_TRUSTED_ORIGINS                  | []                         | JSON list of trusted origins for CSRF                          |
| DBHOST                                | host.docker.internal       | DB host url/string                                             |
| DBPORT                                | 5432                       | DB connection port                                             |
| DBNAME                                | discoveruni                | DB name to use                                                 |
| DBUSER                                | <username>                 | DB user                                                        |
| DBPASSWORD                            | <password>                 | DB password                                                    |
| SEARCHAPIHOST                         | <searchapihost>            | The url endpoint for the search api                            |
| SEARCH_V2_API                         | <searchv2api>              | The url endpoint for the V2 search api                         |
| DATASETAPIHOST                        | <datasetapihost>           | The url endpoint for the dataset api                           |
| WIDGETAPIHOST                         | <widgetapihost>            | The url endpoint for the widget api                            |
| V2_WIDGET_HOST                        | <v2widgethost>             | The url endpoint for the V2 widget host                        |
| WIDGETAPIKEY                          | <widgetaccesskey>          | The access key for the api for the widget                      |
| DATASETAPIKEY                         | <datasetaccesskey>         | The access key for the api for the site                        |
| AZURECOSMOSDBURI                      | <cosmosdburi>              | The URI for Azure Cosmos DB                                    |
| AZURECOSMOSDBKEY                      | <cosmosdbkey>              | The access key for Azure Cosmos DB                             |
| AZURE_ACCOUNT_NAME                    | <azureaccountname>         | The name of the account for image storage                      |
| AZURE_ACCOUNT_KEY                     | <azureaccountkey>          | The access key to account for image storage                    |
| AZURE_ACCOUNT                         | <azureaccount>             | The account for image storage                                  |
| AZURE_CONTAINER                       | <azurecontainer>           | The container name for image storage                           |
| AZURE_SUBJECTS_CONTAINER              | <azurecontainer>           | The container name for subject data storage                    |
| JSONFILES_STORAGE_CONTAINER           | <azurecontainer>           | The container URI for the json files                           |
| SITEMAP_STORAGE_CONTAINER             | <azurecontainer>           | The container URI for the sitemap files                        |
| SITEMAP_INSTITUTIONS_LOCATION         | <sitemap file path & name> | Tells the app where the dynamic institutions sitemap is stored |
| SITEMAP_COURSES_LOCATION              | <sitemap file path & name> | Tells the app where the dynamic courses sitemaps are stored    |
| AZURE_EMAIL_SERVICE_CONNECTION_STRING | <connectionstring>         | Connection string for Azure Email Service                      |
| AZURE_EMAIL_OUTGOING_EMAIL_ADDRESS    | <emailaddress>             | The e-mail address used for notifications                      |
| EMAIL_BACKEND                         | <emailbackend>             | Django email backend to use                                    |
| SORT_BY_SUBJECT_LIMIT                 | 5000                       | Used to determine how to display subjects                      |

# Getting Started

## Create and set up virtual environment (python 3.14)

```
$ python3.14 -m venv .venv
$ source .venv/bin/activate
$ python -m pip install --upgrade pip
$ pip install -r requirements.txt
$ pip install -r dev.requirements.txt
```

## Run Docker

```
$ docker-compose up
```

## Import database

Add a seed sql file to the root of the project and then run the following command:

```
cat <your-sql-file>.sql | docker exec -i wagtail-cms-db-1 psql -U docker -d django
```

## Open browser

Open a browser and navigate to http://localhost:8000/

# Other Stuff

## Adding Environment Variables

If you add environment variable to `docker-compose.yml` don't forget to also add it to `CMS/settings/base.py`

## Continuous Integration and Deployment Pipeline

The continuous integration and deployment pipeline for this project is implemented using Azure DevOps pipelines.

### Frontend asset builds

The preprod and prod pipelines fetch the `main` and `search-only` frontend assets from their own Azure Blob Storage account before building the Docker image. The Dockerfile runs `collectstatic`, so the fetch step must remain before the Docker build. Configure each pipeline's variable group (`frontend-preprod` or `frontend-prod`) with `FRONTEND_STORAGE_ACCOUNT`, `FRONTEND_STORAGE_CONTAINER`, and `FRONTEND_TARGET_ENVIRONMENT`; the Azure service connections are `preprod-frontend-storage` and `prod-frontend-storage` respectively. The service connection provides the Azure CLI identity used by `DefaultAzureCredential`.

Preprod normally leaves `FRONTEND_BUILD_ID` and `FRONTEND_EXPECTED_COMMIT` blank and resolves the latest complete build. Prod is a separate pipeline: pass the preprod run's `FRONTEND_BUILD_ID_RESOLVED` and `FRONTEND_COMMIT_RESOLVED` values as its two runtime parameters so the prod account is checked for the matching build and commit. The deploy step writes the resolved build details to `coursesearch/static/searchapp/frontend_build.json` and publishes them in the pipeline summary. The frontend repository's `docs/blob-storage-contract.md` is the source of truth for the blob layout and metadata contract.

### Continuous Integration

The continuous integration pipeline for the project is defined in yml files in the root of the project, all starting
with 'azure-pipelines'.

There are 3 pipelines defined in the project.

#### CI test

_Defined in 'azure-pipelines.yml'_

This pipeline should run on every push to Github from feature, bug and refactor branches. All this pipeline does is run
the tests to regression check the new code.

#### Pre prod build

_Defined in 'pre-prod-azure-pipelines.yml'_

This pipeline should run on every push to Github from a release branch. This pipeline runs the tests and, if they pass,
builds a docker container and pushes it to the pre-prod container registry.

#### Production build

_Defined in 'prod-azure-pipelines.yml'_

This pipeline should run on every push to Github on the master branch. This pipeline runs the tests and, if they pass,
builds a docker container and pushes it to the prod container registry.

### Continuous Deployment

The continuous deployment pipeline is defined through the Azure DevOps pipeline UI.

There are 2 pipelines setup for the project.

#### Pre prod deploy

The pipeline runs when the a new container is pushed to the pre-prod container registry, it pulls the container on to
the WebApp server and starts the container.

#### Production deploy

The pipeline runs when the a new container is pushed to the prod container registry, it pulls the container on to the
WebApp server and starts the container.

## Deployment Details

### Deployment Files

The `deploy_files` folder contains files specifically used for deploying the application to production and
pre-production environments.

- `Dockerfile`: This Dockerfile is used by the Azure DevOps pipelines to build the production-ready container image. It
  differs from the root `Dockerfile` by including production-specific configurations and dependencies.
- `docker-entrypoint.sh`: This script is the entry point for the deployed container. It handles running database
  migrations and starting the Gunicorn server with gevent workers.
- `docker-entrypoint-readonly.sh`: A variant of the entry point script for read-only environments.

### Requirements Files and Managing Requirements

#### Requirements Files

The application uses the following requirements files for Python packages:

1. `requirements.txt`: Contains the core top-level dependencies required to run the Wagtail CMS application in all
   environments (development, test, and production). We maintain top-level dependencies directly in the
   `requirements.txt` file.
2. `requirements-deploy.txt`: Contains additional dependencies required specifically for the deployed production
   environment, such as `gevent` for the Gunicorn worker class.
3. `requirements.dev.txt`: Contains development and auditing tools such as `pip_audit`.
4. `full_requirements.txt`: Contains a full frozen snapshot of all installed packages and sub-dependencies generated
   during the audit process.

Both `requirements.txt` and `requirements-deploy.txt` are needed to build the production container image.

#### Managing Requirements & Vulnerability Auditing

We maintain the top-level `requirements.txt` directly in the `requirements.txt` file.

** Pre-Push / Pre-Release Vulnerability Checks:**
We run a script before pushing or releasing that flags vulnerable pip packages using `pip_audit`.

- The audit script performs a `pip freeze` of all installed packages in the environment and freezes them into
  `full_requirements.txt`.
- It then audits `full_requirements.txt` using `pip_audit` for any known security vulnerabilities.
- If vulnerable packages are found, the script highlights them and prompts the user to confirm whether they cannot be
  remediated at this time before proceeding with the push.
- If no vulnerabilities are detected, the check passes and the push proceeds automatically.

##### Setting up the Pre-Push Hook

1. Install the development dependencies:
   ```bash
   pip install -r requirements.dev.txt
   ```

2. Enable the pre-push hook in your local Git repository:
   ```bash
   ln -s ../../bin/pre-push .git/hooks/pre-push
   # or
   cp bin/pre-push .git/hooks/pre-push && chmod +x .git/hooks/pre-push
   ```

3. You can also run the vulnerability audit manually at any time:
   ```bash
   ./bin/check_vulnerabilities
   ```

### Deployed Environment Requirements

In the deployed environment, the `deploy_files/docker-entrypoint.sh` file is critical as it ensures the database is
migrated and the application server (Gunicorn) is correctly configured and started.

### Releases

Releases of the code are following the major/minor/patch pattern for release numbering.

##### Automated release process

- ensure there are no uncommitted changes in your local repository
- call the 'release' command in the bin directory, passing as a parameter either major/minor/patch.

#### Finishing a release

Once a release has been signed off and deployed to production, you need to:

- merge the release branch into master and to development.
- tag master with the release number at the point it was merged in.
- delete the release branch

## Performance and Reliability

### Widget Proxy Timeout

The `proxy_content` endpoint, used by the v2 widget and related API endpoints, includes a **10-second timeout** for
external requests to the widget host (`WIDGET_HOST`).

This change ensures that:

- **Server Resources:** Prevents application threads from hanging indefinitely if the external service is slow or
  unresponsive.
- **User Experience:** Provides a deterministic failure state (502 Bad Gateway) after 10 seconds, rather than an
  infinite loading state.
- **System Stability:** Protects the CMS from cascading failures during periods of external service degradation.

## Contributing

See [CONTRIBUTING](CONTRIBUTING.md) for details.

## License

See [LICENSE](LICENSE.md) for details.

`pip install pipdeptree`
