output "network_name" {
  value = docker_network.ai_platform.name
}

output "litellm_url" {
  value = "http://localhost:${var.litellm_port}"
}

output "environment" {
  value = var.environment
}
output "fastapi_url" {
  value = "http://localhost:${var.fastapi_port}"
}