resource "yandex_compute_disk" "app" {
  allow_recreate = null
  block_size     = 4096
  description    = null
  folder_id      = var.folder_id
  image_id       = var.image_id
  kms_key_id     = null
  labels         = {}
  name           = null
  size           = 8
  snapshot_id    = null
  type           = "network-hdd"
  zone           = "ru-central1-a"
  disk_placement_policy {
    disk_placement_group_id = ""
  }
  hardware_generation {
    legacy_features {
      pci_topology = "PCI_TOPOLOGY_V1"
    }
  }
}

# __generated__ by Terraform from "enpfk0u0arg61g7denrk"
resource "yandex_compute_instance" "app" {
  allow_recreate            = null
  allow_stopping_for_update = null
  description               = null
  folder_id                 = var.folder_id
  labels                    = {}
  metadata                  = {}
  name                      = var.app_instance_name
  network_acceleration_type = "standard"
  platform_id               = "standard-v3"
  service_account_id        = "aje3dfeo5l4k4lov3p5q"
  zone                      = "ru-central1-a"
  boot_disk {
    auto_delete = true
    device_name = null
    disk_id     = yandex_compute_disk.app.id
    mode        = "READ_WRITE"
    initialize_params {
      block_size = 4096
      image_id   = var.image_id
      kms_key_id = null
      size       = 8
      type       = "network-hdd"
    }
  }
  metadata_options {
    aws_v1_http_endpoint = 1
    aws_v1_http_token    = 2
    aws_v2_http_endpoint = 1
    aws_v2_http_token    = 1
    gce_http_endpoint    = 1
    gce_http_token       = 1
  }
  network_interface {
    index              = 0
    ip_address         = var.app_private_ip
    ipv4               = true
    ipv6               = false
    nat                = true
    nat_ip_address     = var.app_public_ip
    security_group_ids = [yandex_vpc_security_group.app.id]
    subnet_id          = yandex_vpc_subnet.a.id
  }
  placement_policy {
    host_affinity_rules       = []
    placement_group_id        = null
    placement_group_partition = 0
  }
  resources {
    core_fraction = var.app_core_fraction
    cores         = var.app_cores
    gpus          = 0
    memory        = var.app_memory
  }
  scheduling_policy {
    preemptible = false
  }
}
