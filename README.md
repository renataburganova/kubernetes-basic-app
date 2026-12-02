# Kubernetes: backend + frontend

Небольшое приложение для демонстрации базовых возможностей Kubernetes.

- **Backend** — Flask HTTP-сервис на внутреннем порту `8080`. Возвращает JSON с именем Pod.
- **Frontend** — Flask HTTP-сервис на `8080`. Принимает внешние запросы и проксирует `/` в backend через DNS-имя Kubernetes Service `backend-service`.
- **Backend Deployment** поддерживает 3 реплики; frontend — 2.
- **backend-service** имеет тип `ClusterIP` и доступен только внутри кластера.
- **frontend-service** имеет тип `LoadBalancer` и получает внешний IP через `minikube tunnel`.

## Требования

- Docker
- Minikube
- kubectl

## Запуск на Minikube

Команды выполняются из корня репозитория.

### 1. Запустить кластер

```bash
minikube start
kubectl cluster-info
```

### 2. Собрать образы

Переключаем Docker CLI на Docker-демон Minikube, чтобы образы сразу были доступны узлам кластера:

```bash
eval $(minikube docker-env)
docker build -t kubernetes-basic-backend:1.0 ./backend
docker build -t kubernetes-basic-frontend:1.0 ./frontend
```

Для PowerShell используйте `minikube docker-env --shell powershell` и выполните выведенные команды окружения, затем соберите образы теми же `docker build`.

### 3. Применить Kubernetes-манифесты

```bash
kubectl apply -f k8s/backend-deployment.yaml
kubectl apply -f k8s/backend-service.yaml
kubectl apply -f k8s/frontend-deployment.yaml
kubectl apply -f k8s/frontend-service.yaml
```

Или применить весь каталог:

```bash
kubectl apply -f k8s/
```

Дождаться готовности:

```bash
kubectl rollout status deployment/backend
kubectl rollout status deployment/frontend
kubectl get deployments,pods,services
```

### 4. Выдать frontend внешний IP

В отдельном терминале запустите и оставьте работающим:

```bash
minikube tunnel
```

В другом терминале проверьте назначенный адрес:

```bash
kubectl get service frontend-service
```

У `frontend-service` в колонке `EXTERNAL-IP` должен появиться IP (не `<pending>`). Откройте:

```text
http://<EXTERNAL-IP>/
```

Проверка из терминала:

```bash
curl http://<EXTERNAL-IP>/
curl http://<EXTERNAL-IP>/health
```

Корневой endpoint должен вернуть JSON с `service`, `message` и `pod`. При повторных запросах поле `pod` может меняться — запросы распределяются между репликами backend.

## Проверка Kubernetes

```bash
# Количество реплик и состояние Deployment
kubectl get deployments

# Список Pod и их меток
kubectl get pods -o wide --show-labels

# Сервис backend доступен внутри кластера
kubectl get service backend-service

# Убедиться, что backend действительно масштабирован
kubectl scale deployment/backend --replicas=4
kubectl get pods -l app=backend
kubectl scale deployment/backend --replicas=3

# Проверить логи
kubectl logs deployment/backend
kubectl logs deployment/frontend

# Проверить маршрутизацию изнутри кластера
kubectl run curl-test --rm -it --restart=Never --image=curlimages/curl -- \
  curl -s http://backend-service/

# Проверить восстановление Pod: удалить один Pod по имени из kubectl get pods
kubectl delete pod <backend-pod-name>
kubectl get pods -w
```

## Остановка и очистка

```bash
kubectl delete -f k8s/
minikube stop
```

Для полного удаления кластера:

```bash
minikube delete
```

## Структура проекта

```text
.
├── backend/
│   ├── app.py
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── app.py
│   ├── requirements.txt
│   └── Dockerfile
├── k8s/
│   ├── backend-deployment.yaml
│   ├── backend-service.yaml
│   ├── frontend-deployment.yaml
│   └── frontend-service.yaml
├── .gitignore
└── README.md
```

## Архитектура и соответствие DoD

```text
Клиент
  |
  | HTTP :80 (внешний IP)
  v
frontend-service (LoadBalancer)
  |
  v
Frontend Deployment (2 Pod, :8080)
  |
  | HTTP через DNS: backend-service:80
  v
backend-service (ClusterIP)
  |
  v
Backend Deployment (3 Pod, :8080)
```

- [x] Backend Deployment YAML с несколькими репликами
- [x] Frontend Deployment YAML
- [x] Backend Service YAML (внутренний ClusterIP)
- [x] Frontend Service YAML (внешний LoadBalancer IP)
- [x] README с командами запуска и тестирования
- [x] Исходный код и Dockerfile обоих приложений

**Примечание:** `minikube tunnel` должен оставаться запущенным, пока используется внешний IP LoadBalancer. В облачном Kubernetes внешний IP обычно выделяет облачный LoadBalancer-controller.
