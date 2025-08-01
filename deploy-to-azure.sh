#!/bin/bash
# filepath: deploy-to-azure.sh

# Variables
RESOURCE_GROUP="agent-rg"
LOCATION="swedencentral"
CONTAINERAPPS_ENVIRONMENT="agent-env"
REGISTRY_NAME="webappmano9876"
REGISTRY_LOGIN_SERVER="${REGISTRY_NAME}.azurecr.io"
ENVIRONMENT="agent-env"
API_NAME=backend
FRONTEND_NAME="frontend"

# Create resource group if not exists
az group create --name $RESOURCE_GROUP --location $LOCATION --tags "project=agent"

# Create Azure Container Registry
az acr create --resource-group $RESOURCE_GROUP --name $REGISTRY_NAME --sku Basic
az acr login --name $REGISTRY_NAME

# Build and push Docker images to ACR
docker-compose build
docker-compose push

# Create Container Apps environment
az containerapp env create \
  --name $CONTAINERAPPS_ENVIRONMENT \
  --resource-group $RESOURCE_GROUP \
  --location $LOCATION

ENV_VARS=""
if [ -f "./backend/azure.env" ]; then
  while IFS= read -r line || [ -n "$line" ]; do
    # Skip comments and empty lines
    echo $line
    [[ $line =~ ^# ]] && continue
    [[ -z $line ]] && continue
    
    # Extract key and value
    if [[ $line =~ ^([^=]+)=(.*)$ ]]; then
      key="${BASH_REMATCH[1]}"
      value="${BASH_REMATCH[2]}"
      echo "Key: $key, Value: $value"
      # Remove quotes if present
      value="${value%\"}"
      value="${value#\"}"
      value="${value%\'}"
      value="${value#\'}"
      
      # Append to env vars string
      if [ -z "$ENV_VARS" ]; then
        ENV_VARS="$key=$value"
      else
        ENV_VARS="$ENV_VARS $key=$value"
      fi
    fi
  done < "./backend/azure.env"
  echo "Loaded environment variables from backend/.env"
else
  echo "Warning: backend/.env file not found. No environment variables will be set."
fi

az containerapp create \
  --name $REGISTRY_NAME-$API_NAME \
  --resource-group $RESOURCE_GROUP \
  --environment $ENVIRONMENT \
  --image $REGISTRY_NAME.azurecr.io/$API_NAME \
  --target-port 8080 \
  --ingress external \
  --registry-server $REGISTRY_LOGIN_SERVER \
  --query properties.configuration.ingress.fqdn \
  --env-vars $ENV_VARS

API_BASE_URL=$(az containerapp show --resource-group $RESOURCE_GROUP --name $API_NAME --query properties.configuration.ingress.fqdn -o tsv)


ENV_VARS=""
if [ -f "./frontend/.env" ]; then
  while IFS= read -r line || [ -n "$line" ]; do
    # Skip comments and empty lines
    echo $line
    [[ $line =~ ^# ]] && continue
    [[ -z $line ]] && continue
    
    # Extract key and value
    if [[ $line =~ ^([^=]+)=(.*)$ ]]; then
      key="${BASH_REMATCH[1]}"
      value="${BASH_REMATCH[2]}"
      echo "Key: $key, Value: $value"
      # Remove quotes if present
      value="${value%\"}"
      value="${value#\"}"
      value="${value%\'}"
      value="${value#\'}"
      
      # Append to env vars string
      if [ -z "$ENV_VARS" ]; then
        ENV_VARS="$key=$value"
      else
        ENV_VARS="$ENV_VARS $key=$value"
      fi
    fi
  done < "./frontend/.env"
  echo "Loaded environment variables from frontend/.env"
else
  echo "Warning: backend/.env file not found. No environment variables will be set."
fi

# Deploy web frontend
az containerapp create \
  --name $REGISTRY_NAME-$FRONTEND_NAME \
  --resource-group $RESOURCE_GROUP \
  --environment $ENVIRONMENT \
  --image $REGISTRY_NAME.azurecr.io/$FRONTEND_NAME  \
  --target-port 3000 \
  --ingress external \
  --registry-server $REGISTRY_LOGIN_SERVER \
  --query properties.configuration.ingress.fqdn \
  --env-vars VITE_ENDPOINT=wss://$API_BASE_URL

# Get the application URLs
echo "Web Frontend URL: $(az containerapp show -n $FRONTEND_NAME -g $RESOURCE_GROUP --query properties.configuration.ingress.fqdn -o tsv)"
echo "Backend URL: $(az containerapp show -n $$API_NAME -g $RESOURCE_GROUP --query properties.configuration.ingress.fqdn -o tsv)"