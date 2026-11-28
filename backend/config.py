import os

JWT_SECRET_ENV = "JWT_SECRET_KEY"
JWT_SECRET_MIN_LENGTH = 32

# Valor que o código usava quando a variável faltava. Ficou público no
# repositório, então nunca vale como segredo.
_LEGACY_DEFAULT_SECRET = "caw-ops-intelligence-secret-key-2024"


def get_jwt_secret(environ=None) -> str:
    """Lê JWT_SECRET_KEY e falha se faltar ou se for fraca demais.

    Não existe valor padrão. Nos testes, quem chama define a variável antes
    de importar a aplicação.
    """
    env = os.environ if environ is None else environ
    secret = (env.get(JWT_SECRET_ENV) or "").strip()
    if not secret:
        raise RuntimeError(
            f"{JWT_SECRET_ENV} não está definida. Defina uma chave aleatória "
            f"com pelo menos {JWT_SECRET_MIN_LENGTH} caracteres, por exemplo: "
            'python -c "import secrets; print(secrets.token_urlsafe(48))"'
        )
    if secret == _LEGACY_DEFAULT_SECRET:
        raise RuntimeError(
            f"{JWT_SECRET_ENV} usa o valor antigo que estava no código. "
            "Gere uma chave nova."
        )
    if len(secret) < JWT_SECRET_MIN_LENGTH:
        raise RuntimeError(
            f"{JWT_SECRET_ENV} é curta demais ({len(secret)} caracteres). "
            f"Use pelo menos {JWT_SECRET_MIN_LENGTH}."
        )
    return secret
