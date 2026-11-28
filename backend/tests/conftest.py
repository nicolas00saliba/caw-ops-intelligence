import os

# Valor fixo só para os testes. A aplicação não tem valor padrão: sem esta
# variável, importar routes.auth falha.
TEST_JWT_SECRET = "segredo-so-de-teste-com-mais-de-32-caracteres"
os.environ.setdefault("JWT_SECRET_KEY", TEST_JWT_SECRET)
