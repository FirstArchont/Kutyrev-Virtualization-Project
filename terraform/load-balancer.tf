resource "yandex_lb_target_group" "app" {
  folder_id = var.folder_id
  name      = "movie-time-targets"
  region_id = "ru-central1"
  target {
    address   = yandex_compute_instance.app.network_interface[0].ip_address
    subnet_id = yandex_vpc_subnet.a.id
  }
}

# __generated__ by Terraform from "ajcrq0g7dtjpdhdla87b"
resource "yandex_lb_network_load_balancer" "app" {
  allow_zonal_shift   = false
  deletion_protection = false
  description         = null
  folder_id           = var.folder_id
  labels              = {}
  name                = "movie-time-nlb"
  region_id           = "ru-central1"
  type                = "external"
  attached_target_group {
    target_group_id = yandex_lb_target_group.app.id
    healthcheck {
      healthy_threshold   = 2
      interval            = 2
      name                = "movie-time-health"
      timeout             = 1
      unhealthy_threshold = 2
      http_options {
        path = "/health"
        port = var.app_port
      }
    }
  }
  listener {
    name        = "movie-time-listener"
    port        = var.load_balancer_port
    protocol    = "tcp"
    target_port = var.app_port
    external_address_spec {
      address    = var.load_balancer_public_ip
      ip_version = "ipv4"
    }
  }
}

# __generated__ by Terraform from "enpmbsfq91f4avpifiu9"
