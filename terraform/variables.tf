variable "environment" {
  description = "Environment name"
  type        = string
  default     = "dev"
}

variable "fastapi_port" {
  description = "FastAPI exposed port"
  type        = number
  default     = 8000
}

variable "litellm_port" {
  description = "LiteLLM exposed port"
  type        = number
  default     = 4000
}

variable "postgres_user" {
  type      = string
  default   = "litellm"
  sensitive = true
}

variable "postgres_password" {
  type      = string
  default   = "litellm"
  sensitive = true
}

variable "postgres_db" {
  type    = string
  default = "litellm"
}

