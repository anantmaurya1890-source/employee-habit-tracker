from passlib.context import CryptContext
pwd_context = CryptContext(schemes=['bcrypt'], deprecated='auto')
hash = "$2b$12$3xj5bGZKpBvyzRExCJqpfOGQFPrFdKzPhLUbBFgKKEStmAtMeivW6"
result = pwd_context.verify('password123', hash)
print(f'Verify result: {result}')