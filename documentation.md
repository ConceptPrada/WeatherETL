# Typical Commands for Running

```
docker run --name my-postgres -e POSTGRES_USER=myuser -e POSTGRES_PASSWORD=mysecretpassword -e POSTGRES_DB=mydb -p 5432:5432 -v pgdata18:/var/lib/postgresql -d postgres:18
```

```
PYTHON VIRTUAL ENV
pip freeze > requirements.txt
pip install -r requirements.txt
python -m venv myfirstproject
```