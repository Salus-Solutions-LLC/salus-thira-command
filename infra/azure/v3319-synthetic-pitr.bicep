targetScope = 'resourceGroup'

param runId string
param tenantId string
param fixture string
param image string
param restoreUtc string = ''
@allowed(['identity', 'source', 'job', 'restore'])
param phase string
@allowed(['Standard_B2s'])
param serverSku string
@allowed(['Burstable'])
param serverTier string

var prefix = 'salcapa-pitr319-${runId}'
var tags = { salusExercise: 'v3319-synthetic-pitr', salusRun: runId }
var stem = 'salcapa-dev-b48224'
var pgNetwork = {
  delegatedSubnetResourceId: resourceId('Microsoft.Network/virtualNetworks/subnets', '${stem}-vnet', 'postgresql')
  privateDnsZoneArmResourceId: resourceId('Microsoft.Network/privateDnsZones', 'privatelink.postgres.database.azure.com')
  publicNetworkAccess: 'Disabled'
}
var pgAuth = { activeDirectoryAuth: 'Enabled', passwordAuth: 'Disabled', tenantId: tenantId }

resource identity 'Microsoft.ManagedIdentity/userAssignedIdentities@2023-01-31' = if (phase == 'identity') {
  name: '${prefix}-id'
  location: 'southcentralus'
  tags: tags
}

resource jobIdentity 'Microsoft.ManagedIdentity/userAssignedIdentities@2023-01-31' existing = {
  name: '${prefix}-id'
}

resource registry 'Microsoft.ContainerRegistry/registries@2023-07-01' existing = {
  name: 'salcapadevb48224acr'
}

resource registryPull 'Microsoft.Authorization/roleAssignments@2022-04-01' = if (phase == 'identity') {
  name: guid(registry.id, prefix, 'v3319-synthetic-pitr-pull')
  scope: registry
  properties: {
    principalId: identity!.properties.principalId
    principalType: 'ServicePrincipal'
    roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', '7f951dda-4ed3-4680-a7ca-43fe172d538d')
  }
}

resource seedServer 'Microsoft.DBforPostgreSQL/flexibleServers@2024-08-01' = if (phase == 'source') {
  name: '${prefix}-s'
  location: 'southcentralus'
  tags: tags
  identity: { type: 'SystemAssigned' }
  sku: { name: serverSku, tier: serverTier }
  properties: {
    availabilityZone: '1'
    createMode: 'Default'
    version: '16'
    authConfig: pgAuth
    backup: { backupRetentionDays: 7, geoRedundantBackup: 'Disabled' }
    highAvailability: { mode: 'Disabled' }
    storage: { storageSizeGB: 32, type: 'Premium_LRS', autoGrow: 'Disabled' }
    network: pgNetwork
  }
}

resource restoredServer 'Microsoft.DBforPostgreSQL/flexibleServers@2024-08-01' = if (phase == 'restore') {
  name: '${prefix}-r'
  location: 'southcentralus'
  tags: tags
  properties: {
    availabilityZone: '1'
    createMode: 'PointInTimeRestore'
    sourceServerResourceId: resourceId('Microsoft.DBforPostgreSQL/flexibleServers', '${prefix}-s')
    pointInTimeUTC: restoreUtc
    network: pgNetwork
  }
}

resource job 'Microsoft.App/jobs@2025-01-01' = if (phase == 'job') {
  name: '${prefix}-job'
  location: 'southcentralus'
  tags: tags
  identity: {
    type: 'UserAssigned'
    userAssignedIdentities: { '${jobIdentity.id}': {} }
  }
  properties: {
    environmentId: resourceId('Microsoft.App/managedEnvironments', '${stem}-aca-env')
    workloadProfileName: 'Consumption'
    configuration: {
      triggerType: 'Manual'
      replicaRetryLimit: 0
      replicaTimeout: 600
      manualTriggerConfig: { parallelism: 1, replicaCompletionCount: 1 }
      registries: [{ server: 'salcapadevb48224acr.azurecr.io', identity: jobIdentity.id }]
    }
    template: {
      containers: [{
        name: 'recovery-check'
        image: image
        command: ['python']
        args: ['-c', fixture]
        resources: { cpu: json('0.5'), memory: '1Gi' }
        env: [
          { name: 'AZURE_CLIENT_ID', value: jobIdentity.properties.clientId }
          { name: 'SALUS_POSTGRES_USER', value: jobIdentity.name }
          { name: 'PITR_RUN_ID', value: runId }
          { name: 'PITR_MODE', value: 'unconfigured' }
        ]
      }]
    }
  }
}

output temporaryPrincipalId string = phase == 'identity' ? identity!.properties.principalId : ''
