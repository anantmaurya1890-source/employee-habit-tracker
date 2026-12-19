from passlib.context import CryptContext
pwd_context = CryptContext(schemes=['bcrypt'], deprecated='auto')

# Test with a fresh hash
fresh_hash = pwd_context.hash('password123')
print(f'Fresh hash: {fresh_hash}')
result = pwd_context.verify('password123', fresh_hash)
print(f'Fresh verify: {result}')

# Check existing hash
existing = "$2b$12$3xj5bGZKpBvyzRExCJqpfOGQFPrFdKzPhLUbBFgKKEStmAtMeivW6"
print(f'Existing hash: {existing}')
print(f'Existing verify: {pwd_context.verify("password123", existing)}')

# Check length
import bcrypt
print(f'Bcrypt version: {bcrypt.__version__}')
print(f'Bcrypt __about__: {getattr(bcrypt, "__about__", "NOT FOUND")}')