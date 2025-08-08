# 📧 Exemplo de Configuração de Email
# 
# COPIE ESTE ARQUIVO PARA email_config.py E CONFIGURE SUAS CREDENCIAIS
# 
# IMPORTANTE: Nunca commite suas credenciais reais no Git!

# =====================================
# CONFIGURAÇÕES PRINCIPAIS
# =====================================

# Habilitar/desabilitar emails
EMAIL_ENABLED = False  # Mude para True após configurar

# =====================================
# CONFIGURAÇÕES SMTP
# =====================================

# Gmail (mais comum)
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SMTP_USE_TLS = True

# Outlook/Hotmail
# SMTP_SERVER = "smtp-mail.outlook.com"
# SMTP_PORT = 587
# SMTP_USE_TLS = True

# Yahoo
# SMTP_SERVER = "smtp.mail.yahoo.com"
# SMTP_PORT = 587
# SMTP_USE_TLS = True

# =====================================
# CREDENCIAIS (CONFIGURE AQUI!)
# =====================================

SMTP_USERNAME = "SEU_EMAIL@gmail.com"
SMTP_PASSWORD = "SUA_SENHA_DE_APP"  # Para Gmail: gere em https://myaccount.google.com/apppasswords

# =====================================
# CONFIGURAÇÕES DE ENVIO
# =====================================

EMAIL_FROM = "SEU_EMAIL@gmail.com"  # Mesmo que SMTP_USERNAME
EMAIL_TO = [
    "admin@empresa.com",
    "responsavel.ti@empresa.com",
    # "suporte@empresa.com",  # Adicione mais conforme necessário
]

# =====================================
# CONFIGURAÇÕES DE ALERTAS
# =====================================

# Quando enviar emails automáticos
SEND_ON_CRITICAL = True     # Pontuação < 50% (problemas graves)
SEND_ON_WARNING = True      # Pontuação < 75% (atenção necessária)
SEND_ON_SUCCESS = False     # Pontuação >= 90% (tudo funcionando)

# Configurações avançadas
EMAIL_SUBJECT_PREFIX = "[TOMCAT MONITOR]"
EMAIL_COOLDOWN = 300  # Segundos entre emails (300 = 5 minutos)

# =====================================
# INSTRUÇÕES DETALHADAS
# =====================================

"""
PASSO A PASSO PARA GMAIL:

1. Ative a verificação em 2 etapas:
   - Vá em: https://myaccount.google.com/security
   - Ative "Verificação em 2 etapas"

2. Gere uma senha de app:
   - Vá em: https://myaccount.google.com/apppasswords
   - Selecione "App" > "Outro (nome personalizado)"
   - Digite: "Tomcat Monitor"
   - Copie a senha gerada (16 caracteres)

3. Configure neste arquivo:
   - SMTP_USERNAME: seu email completo
   - SMTP_PASSWORD: a senha de app gerada (NÃO sua senha normal!)
   - EMAIL_FROM: mesmo email
   - EMAIL_TO: lista dos destinatários

4. Mude EMAIL_ENABLED para True

5. Teste enviando um email:
   python main.py

PASSO A PASSO PARA OUTLOOK:

1. Use autenticação de 2 fatores
2. Gere uma senha de app no portal da Microsoft
3. Configure:
   SMTP_SERVER = "smtp-mail.outlook.com"
   SMTP_PORT = 587
   SMTP_USE_TLS = True

PARA SERVIDORES CORPORATIVOS:

Consulte seu administrador de TI para:
- Endereço do servidor SMTP
- Porta (geralmente 25, 587 ou 465)
- Tipo de autenticação
- Se requer TLS/SSL
- Credenciais específicas

TESTE MANUAL:

Para testar se as configurações estão corretas, execute:

python -c "
from email_config import *
print(f'Email habilitado: {EMAIL_ENABLED}')
print(f'Servidor: {SMTP_SERVER}:{SMTP_PORT}')
print(f'De: {EMAIL_FROM}')
print(f'Para: {EMAIL_TO}')
"

SEGURANÇA:

- NUNCA use sua senha principal do email
- SEMPRE use senhas de app específicas
- Mantenha este arquivo fora do controle de versão
- Considere usar variáveis de ambiente para produção
"""
