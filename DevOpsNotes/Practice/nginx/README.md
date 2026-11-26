# Простое развертывание nginx с отдачей статики и примитивнейшим беком на go
### Собрать image
```bash 
docker build -t go-backend:nginx ./app/backend/
```
### Запустить бекенд
```bash
docker run -d --rm -p 8080:8080 --name go-backend go-backend:nginx
```
