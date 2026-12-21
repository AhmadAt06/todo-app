#!/usr/bin/env bash
# Sends normal requests and some bad ones to the app,
# so we have something to look at in Grafana and Loki.
#
# usage: ./scripts/traffic.sh [rounds]

URL="${URL:-http://localhost:8000}"
ROUNDS="${1:-20}"

for i in $(seq 1 "$ROUNDS"); do
  # add a todo and read its id from the response
  id=$(curl -s -X POST "$URL/todos" \
    -H "Content-Type: application/json" \
    -d "{\"title\": \"task $i\"}" | sed -n 's/.*"id": *\([0-9]*\).*/\1/p')

  curl -s "$URL/todos" > /dev/null

  # mark every second todo as done, delete every third one
  if [ -n "$id" ] && [ $((i % 2)) -eq 0 ]; then
    curl -s -X PATCH "$URL/todos/$id" -H "Content-Type: application/json" -d '{"done": true}' > /dev/null
  fi
  if [ -n "$id" ] && [ $((i % 3)) -eq 0 ]; then
    curl -s -X DELETE "$URL/todos/$id" > /dev/null
  fi

  # some bad requests every few rounds
  if [ $((i % 4)) -eq 0 ]; then
    curl -s -X POST "$URL/todos" -H "Content-Type: application/json" -d '{"title": ""}' > /dev/null
    curl -s -X PATCH "$URL/todos/99999" -H "Content-Type: application/json" -d '{"done": true}' > /dev/null
    curl -s -X DELETE "$URL/todos/99999" > /dev/null
  fi

  echo "round $i done"
  sleep 0.5
done
