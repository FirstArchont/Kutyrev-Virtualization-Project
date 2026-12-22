resource "yandex_vpc_subnet" "e" {
  description    = "Auto-created default subnet for zone ru-central1-e in alpine-practice-network"
  folder_id      = var.folder_id
  labels         = {}
  name           = "alpine-practice-network-ru-central1-e"
  network_id     = yandex_vpc_network.main.id
  route_table_id = null
  v4_cidr_blocks = ["10.131.0.0/24"]
  zone           = "ru-central1-e"
}

# __generated__ by Terraform from "enp8rd24bucpjoldnh1b"
resource "yandex_vpc_security_group" "default" {
  description = "Default security group for network"
  folder_id   = var.folder_id
  labels      = {}
  name        = "default-sg-enp2q55og698dofo2g0j"
  network_id  = yandex_vpc_network.main.id
  egress {
    description       = null
    from_port         = -1
    labels            = {}
    port              = -1
    predefined_target = null
    protocol          = "ANY"
    security_group_id = null
    to_port           = -1
    v4_cidr_blocks    = ["0.0.0.0/0"]
    v6_cidr_blocks    = []
  }
  ingress {
    description       = null
    from_port         = -1
    labels            = {}
    port              = -1
    predefined_target = null
    protocol          = "ANY"
    security_group_id = null
    to_port           = -1
    v4_cidr_blocks    = ["0.0.0.0/0"]
    v6_cidr_blocks    = []
  }
}

# __generated__ by Terraform from "b1lnl70jvc80ugijlf72"
resource "yandex_vpc_subnet" "f" {
  description    = "Auto-created default subnet for zone ru-central1-f in alpine-practice-network"
  folder_id      = var.folder_id
  labels         = {}
  name           = "alpine-practice-network-ru-central1-f"
  network_id     = yandex_vpc_network.main.id
  route_table_id = null
  v4_cidr_blocks = ["10.132.0.0/24"]
  zone           = "ru-central1-f"
}

# __generated__ by Terraform from "fl81p4b7a1fr6pnpo2ko"
resource "yandex_vpc_subnet" "d" {
  description    = "Auto-created default subnet for zone ru-central1-d in alpine-practice-network"
  folder_id      = var.folder_id
  labels         = {}
  name           = "alpine-practice-network-ru-central1-d"
  network_id     = yandex_vpc_network.main.id
  route_table_id = null
  v4_cidr_blocks = ["10.130.0.0/24"]
  zone           = "ru-central1-d"
}

# __generated__ by Terraform from "fhm94h0fl5050hgdifip"
resource "yandex_vpc_security_group" "app" {
  description = "Security group for Alpine Packer build"
  folder_id   = var.folder_id
  labels      = {}
  name        = "alpine-packer-sg"
  network_id  = yandex_vpc_network.main.id
  egress {
    description       = null
    from_port         = -1
    labels            = {}
    port              = 443
    predefined_target = null
    protocol          = "TCP"
    security_group_id = null
    to_port           = -1
    v4_cidr_blocks    = ["0.0.0.0/0"]
    v6_cidr_blocks    = []
  }
  egress {
    description       = null
    from_port         = -1
    labels            = {}
    port              = 53
    predefined_target = null
    protocol          = "UDP"
    security_group_id = null
    to_port           = -1
    v4_cidr_blocks    = ["0.0.0.0/0"]
    v6_cidr_blocks    = []
  }
  egress {
    description       = null
    from_port         = -1
    labels            = {}
    port              = 80
    predefined_target = null
    protocol          = "TCP"
    security_group_id = null
    to_port           = -1
    v4_cidr_blocks    = ["0.0.0.0/0"]
    v6_cidr_blocks    = []
  }
  egress {
    description    = "YDB-outbound"
    from_port      = -1
    port           = 2135
    protocol       = "TCP"
    to_port        = -1
    v4_cidr_blocks = ["0.0.0.0/0"]
    v6_cidr_blocks = []
  }
  ingress {
    description       = null
    from_port         = -1
    labels            = {}
    port              = 22
    predefined_target = null
    protocol          = "TCP"
    security_group_id = null
    to_port           = -1
    v4_cidr_blocks    = ["0.0.0.0/0"]
    v6_cidr_blocks    = []
  }
  ingress {
    description       = null
    from_port         = -1
    labels            = {}
    port              = 8000
    predefined_target = null
    protocol          = "TCP"
    security_group_id = null
    to_port           = -1
    v4_cidr_blocks    = ["0.0.0.0/0"]
    v6_cidr_blocks    = []
  }
  ingress {
    description       = null
    from_port         = -1
    labels            = {}
    port              = 80
    predefined_target = null
    protocol          = "TCP"
    security_group_id = null
    to_port           = -1
    v4_cidr_blocks    = ["0.0.0.0/0"]
    v6_cidr_blocks    = []
  }
}

# __generated__ by Terraform from "e9bun7p60a5sgd7jefsk"
resource "yandex_vpc_subnet" "a" {
  description    = "Auto-created default subnet for zone ru-central1-a in alpine-practice-network"
  folder_id      = var.folder_id
  labels         = {}
  name           = "alpine-practice-network-ru-central1-a"
  network_id     = yandex_vpc_network.main.id
  route_table_id = null
  v4_cidr_blocks = ["10.128.0.0/24"]
  zone           = "ru-central1-a"
}

# __generated__ by Terraform from "enp2q55og698dofo2g0j"
resource "yandex_vpc_network" "main" {
  description = "Сеть для виртуальной машины Alpine Linux, импортированной из QEMU"
  folder_id   = var.folder_id
  labels      = {}
  name        = var.network_name
}

# __generated__ by Terraform from "movie-time-static-79399861fd10"
