resource "docker_network" "ai_platform" {
  name = "ai-platform-${var.environment}"
}

resource "docker_image" "postgres" {
  name         = "postgres:16-alpine"
  keep_locally = true
}

resource "docker_container" "postgres" {
  name  = "postgres-${var.environment}"
  image = docker_image.postgres.image_id

  networks_advanced {
    name = docker_network.ai_platform.name
  }

  env = [
    "POSTGRES_USER=${var.postgres_user}",
    "POSTGRES_PASSWORD=${var.postgres_password}",
    "POSTGRES_DB=${var.postgres_db}"
  ]
}

resource "docker_image" "litellm" {
  name         = "docker.litellm.ai/berriai/litellm:main-latest"
  keep_locally = true
}

resource "docker_container" "litellm" {
  name  = "litellm-${var.environment}"
  image = docker_image.litellm.image_id

  networks_advanced {
    name = docker_network.ai_platform.name
  }

  ports {
    internal = 4000
    external = var.litellm_port
  }

  env = [
    "DATABASE_URL=postgresql://${var.postgres_user}:${var.postgres_password}@postgres-${var.environment}:5432/${var.postgres_db}",
    "LITELLM_MASTER_KEY=sk-enterprise-ai-lab-master"
  ]

  volumes {
    host_path      = abspath("${path.module}/../gateway/litellm_config.yaml")
    container_path = "/app/config.yaml"
  }

  command = [
    "--config",
    "/app/config.yaml",
    "--port",
    "4000"
  ]

  depends_on = [
    docker_container.postgres
  ]
}
resource "docker_image" "fastapi" {
  name         = "enterprise-ai-platform-lab:latest"
  keep_locally = true
}

resource "docker_container" "fastapi" {
  name  = "fastapi-${var.environment}"
  image = docker_image.fastapi.image_id

  networks_advanced {
    name = docker_network.ai_platform.name
  }

  ports {
    internal = 8000
    external = var.fastapi_port
  }

  env = [
    "LITELLM_URL=http://litellm-${var.environment}:4000",
    "LITELLM_API_KEY=sk-enterprise-ai-lab-master"
  ]

  depends_on = [
    docker_container.litellm
  ]
}