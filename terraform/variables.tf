variable "cloud_id" {
  description = "Yandex Cloud ID"
  type        = string
}

variable "folder_id" {
  description = "Yandex Cloud folder ID"
  type        = string
}

variable "zone" {
  description = "Default availability zone"
  type        = string
  default     = "ru-central1-a"
}

variable "network_name" {
  description = "VPC network name"
  type        = string
  default     = "alpine-practice-network"
}

variable "app_instance_name" {
  description = "Application VM name"
  type        = string
  default     = "alpine-checker"
}

variable "app_cores" {
  description = "Number of vCPU cores"
  type        = number
  default     = 2
}

variable "app_memory" {
  description = "Application VM memory in GB"
  type        = number
  default     = 4
}

variable "app_core_fraction" {
  description = "Application VM CPU core fraction"
  type        = number
  default     = 100
}

variable "app_port" {
  description = "Application HTTP port"
  type        = number
  default     = 8000
}

variable "load_balancer_port" {
  description = "Public load balancer port"
  type        = number
  default     = 80
}

variable "static_bucket_name" {
  description = "Object Storage bucket name"
  type        = string
  default     = "movie-time-static-79399861fd10"
}

variable "image_id" {
  description = "Boot image ID for the application VM"
  type        = string
  default     = "fd8d5e86ii0fp5mr5r71"
}

variable "app_private_ip" {
  description = "Private IP address; null means automatic assignment"
  type        = string
  default     = "10.128.0.23"
  nullable    = true
}

variable "app_public_ip" {
  description = "Public VM IP; null means automatic assignment"
  type        = string
  default     = "89.169.150.233"
  nullable    = true
}

variable "load_balancer_public_ip" {
  description = "Public NLB IP; null means automatic assignment"
  type        = string
  default     = "51.250.81.37"
  nullable    = true
}
