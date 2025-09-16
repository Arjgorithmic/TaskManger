import jwt
from django.conf import settings
from datetime import datetime, timedelta

def create_access_token(user):
    exp = datetime.utcnow() + timedelta(minutes=getattr(settings, 'JWT_ACCESS_TOKEN_EXPIRE_MINUTES', 60))
    payload = {
        'user_id': user.id,
        'username': user.username,
        'role': user.role,
        'exp': exp,
        'iat': datetime.utcnow(),
    }
    token = jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)
    # PyJWT returns str in v2.x; ensure string
    if isinstance(token, bytes):
        token = token.decode('utf-8')
    return token

def decode_token(token):
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise ValueError('Token expired')
    except jwt.InvalidTokenError:
        raise ValueError('Invalid token')
