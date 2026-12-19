targetScope = 'resourceGroup'

param location string = 'southcentralus'
param environmentName string = 'dev'
param uniqueSuffix string
param imageDigest string
param sourceCommit string
param acceptedCommit string
param approvalRecord string
param exerciseScript string
param receiptMarker string
param migrationRun string

var stem = 'salcapa-${environmentName}-${uniqueSuffix}'
var registryName = replace('${stem}acr', '-', '')
var runtimeIdentityName = '${stem}-identity'
// Azure Container Apps Job names are limited to 32 characters.
var jobName = '${stem}-dl-schema'

resource registry 'Microsoft.ContainerRegistry/registries@2023-07-01' existing = {
  name: registryName
}

resource environment 'Microsoft.App/managedEnvironments@2025-01-01' existing = {
  name: '${stem}-aca-env'
}

resource runtimeIdentity 'Microsoft.ManagedIdentity/userAssignedIdentities@2023-01-31' existing = {
  name: runtimeIdentityName
}

resource acceptanceJob 'Microsoft.App/jobs@2025-01-01' = {
  name: jobName
  location: location
  tags: {
    system: 'SalCAPA'
    environment: environmentName
    purpose: 'temporary-discovery-schema-migration'
    approvalRecord: approvalRecord
    discoveryMigrationRun: migrationRun
    acceptedCommit: acceptedCommit
    candidateCommit: sourceCommit
  }
  identity: {
    type: 'UserAssigned'
    userAssignedIdentities: {
      '${runtimeIdentity.id}': {}
    }
  }
  properties: {
    environmentId: environment.id
    workloadProfileName: 'Consumption'
    configuration: {
      triggerType: 'Manual'
      replicaTimeout: 1800
      replicaRetryLimit: 0
      manualTriggerConfig: {
        parallelism: 1
        replicaCompletionCount: 1
      }
      registries: [
        {
          server: registry.properties.loginServer
          identity: runtimeIdentity.id
        }
      ]
    }
    template: {
      containers: [
        {
          name: 'discovery-schema-migration'
          image: imageDigest
          command: [
            'python'
          ]
          args: [
            '-c'
            exerciseScript
          ]
          resources: {
            cpu: json('0.25')
            memory: '0.5Gi'
          }
          env: [
            { name: 'AZURE_CLIENT_ID', value: runtimeIdentity.properties.clientId }
            { name: 'SALUS_DB_BACKEND', value: 'postgres' }
            { name: 'SALUS_POSTGRES_AUTH', value: 'managed_identity' }
            { name: 'SALUS_POSTGRES_HOST', value: 'salcapa-dev-b48224-pg.postgres.database.azure.com' }
            { name: 'SALUS_POSTGRES_DATABASE', value: 'salcapa' }
            { name: 'SALUS_POSTGRES_USER', value: runtimeIdentity.name }
            { name: 'SALUS_POSTGRES_SSLMODE', value: 'require' }
            { name: 'SALUS_ENV', value: 'development' }
            { name: 'SALUS_AUTH_MODE', value: 'oidc' }
            { name: 'SALUS_OIDC_AUTO_PROVISION', value: '0' }
            { name: 'SALUS_SEED_DEMO', value: '0' }
            { name: 'SALUS_ALLOW_RESTORE', value: '0' }
            { name: 'SALUS_ALLOW_SQLITE_PRODUCTION', value: '0' }
            { name: 'SALUS_STORAGE_BACKEND', value: 'local' }
            { name: 'SALUS_SECRET_BACKEND', value: 'environment' }
            { name: 'SALUS_TELEMETRY_BACKEND', value: 'off' }
            { name: 'SALUS_DISCOVERY_MIGRATION_RECEIPT', value: receiptMarker }
          ]
        }
      ]
    }
  }
}

output acceptanceJobName string = acceptanceJob.name
output runtimeIdentityName string = runtimeIdentity.name
output runtimeIdentityObjectId string = runtimeIdentity.properties.principalId
