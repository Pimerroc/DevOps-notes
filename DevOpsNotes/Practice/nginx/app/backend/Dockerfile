# ЛУЧШЕ НЕ ЮЗАТЬ БОЛЬШЕ ТЕГ latest ЭТА ФИГНЯ ВЕСИТ 302МБ и тянется из regestry хрен пойми сколько(она грузилась 3000 секунд и то не до конца)
FROM golang:alpine3.24 as builder
WORKDIR /app

COPY go.mod go.sum ./
RUN go mod download
COPY . .

FROM builder as build-server
RUN go build -o /bin/server ./server

FROM scratch as prod-server
COPY --from=build-server /bin/server /bin/
EXPOSE 8080
ENTRYPOINT ["/bin/server"]
# Итоговый билд получается всего лишь 12Мб
