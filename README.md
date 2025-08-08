# 🚀 Tomcat Health Monitor

Sistema completo de monitoramento e checklist de saúde para Apache Tomcat.
## ⚡ Instalação de Dependências com uv

Recomendado instalar dependências usando [uv](https://github.com/astral-sh/uv):

```bash
# Instale uv (se necessário)
pip install uv
# Instale dependências com uv
uv sync
# Instale dependências do projeto
uv pip install -r requirements.txt

```


## 📋 Funcionalidades

### 🎯 Verificações de Sistema
- **CPU e Memória**: Monitora uso com alertas por níveis críticos
- **Espaço em Disco**: Verifica partições com alertas de capacidade
- **Memória JVM**: Analisa uso da JVM e configurações de heap

### 🎯 Verificações de Processo
- **Processo Tomcat**: Detecta e monitora processos com detalhes completos
- **Uptime**: Calcula tempo de execução do serviço
- **Recursos**: Monitora CPU e memória por processo

### 🎯 Verificações de Rede
- **Portas**: Testa conectividade e tempo de resposta
- **Múltiplas Portas**: Verifica HTTP (8080), HTTPS (8443), AJP (8009), Shutdown (8005)
- **Resposta HTTP**: Testa endpoints com métricas de performance
- **Tomcat Manager**: Verifica disponibilidade e proteção

### 🎯 Verificações de Configuração
- **server.xml**: Analisa configurações de segurança
- **Aplicações**: Lista webapps implantadas com tamanhos
- **Conectores**: Verifica configurações HTTP/HTTPS

### 🎯 Verificações de Logs
- **Análise Inteligente**: Detecta erros e warnings automaticamente
- **Múltiplos Logs**: Catalina, localhost, manager, etc.
- **Contadores**: Quantifica problemas encontrados

### 🎯 Verificações de Segurança
- **Manager Protection**: Verifica proteção do painel de administração
- **Porta Shutdown**: Testa exposição da porta de controle
- **Headers HTTP**: Analisa headers de segurança
- **Versão**: Detecta versões desatualizadas

### 🎯 Alertas por Email
- **Monitoramento Contínuo**: Envia relatórios SEMPRE, independente da pontuação
- **HTML Rico**: Relatórios detalhados em formato HTML e texto
- **Controle de Frequência**: Cooldown de 15 minutos entre envios (configurável)
- **Múltiplos Destinatários**: Suporta lista de emails para monitoramento
- **Informações Completas**: Inclui todas as verificações e métricas de performance

## 🏥 Sistema de Pontuação

O sistema gera uma pontuação baseada em todas as verificações:

- **🟢 90-100%**: Excelente - Sistema funcionando perfeitamente
- **🟡 75-89%**: Bom - Funcionando bem, alguns pontos de atenção
- **🟠 50-74%**: Atenção - Funcionando, mas requer monitoramento
- **🔴 0-49%**: Crítico - Problemas sérios, ação imediata necessária

## 🚀 Como Usar

### Pré-requisitos
- Python 3.8+
- Apache Tomcat em execução

### Instalação
```bash
# Clone ou baixe o projeto
cd tomcat_monitoring

# Instale dependências
pip install -e .

# OU usando uv (recomendado)
uv sync
```

### Configuração de Email (Opcional)
```bash
# 1. Copie o arquivo de configuração de email
cp email_config.py email_config_local.py

# 2. Edite email_config.py com suas credenciais
# - Configure SMTP_USERNAME, SMTP_PASSWORD
# - Defina EMAIL_TO com os destinatários
# - Ajuste configurações de envio

# 3. Para Gmail, gere uma "Senha de App":
# https://myaccount.google.com/apppasswords
```

### Execução
```bash
python main.py
```

## 📊 Exemplo de Saída

```
🚀 Iniciando verificação COMPLETA de saúde do servidor Tomcat...

🎯 VERIFICAÇÕES DE SISTEMA
🟢 Uso de CPU: 15.2%
🟢 Uso de memória: 45.8% (7 GB usado de 16 GB total)
✅ Tomcat encontrado:
   PID: 1234
   Usuário: tomcat
   Uptime: 2:15:30
   Memória: 512.3 MB
   CPU: 5.2%

🎯 VERIFICAÇÕES DE REDE
✅ Porta 8080 está aberta.
🟢 Tempo de resposta da porta: 12.34ms
✅ Página principal: Status 200 (145.67ms)

📊 RESUMO FINAL
🎯 Verificações realizadas: 12
✅ Verificações aprovadas: 11
❌ Verificações com problemas: 1
📈 Pontuação geral: 91.7%

🏥 Status geral: 🟢 EXCELENTE
💡 Recomendação: Sistema funcionando perfeitamente!
```

## � Configuração de Alertas por Email

O sistema pode enviar relatórios automaticamente por email baseado na pontuação de saúde.

### 🔧 Configuração Inicial

1. **Edite o arquivo `email_config.py`**:
```python
# Configurações básicas
EMAIL_ENABLED = True
SMTP_SERVER = "smtp.gmail.com"
SMTP_USERNAME = "seu_email@gmail.com"
SMTP_PASSWORD = "sua_senha_de_app"  # NÃO use sua senha normal!

# Destinatários
EMAIL_TO = [
    "admin@empresa.com",
    "suporte@empresa.com"
]

# Quando enviar (NOVA LÓGICA: Monitoramento Contínuo)
# O sistema agora SEMPRE envia relatórios para monitoramento contínuo
SEND_ON_CRITICAL = True    # Mantido para compatibilidade
SEND_ON_WARNING = True     # Mantido para compatibilidade  
SEND_ON_SUCCESS = True     # Mantido para compatibilidade

# Controle de frequência (IMPORTANTE!)
EMAIL_COOLDOWN = 900       # 15 minutos entre relatórios (evita spam)
```

2. **Para Gmail - Configurar Senha de App**:
   - Ative verificação em 2 etapas: https://myaccount.google.com/security
   - Gere senha de app: https://myaccount.google.com/apppasswords
   - Use essa senha no `SMTP_PASSWORD`

3. **Outros Provedores**:
```python
# Outlook/Hotmail
SMTP_SERVER = "smtp-mail.outlook.com"
SMTP_PORT = 587

# Yahoo
SMTP_SERVER = "smtp.mail.yahoo.com"
SMTP_PORT = 587

# Servidor corporativo
SMTP_SERVER = "mail.empresa.com"
SMTP_PORT = 25  # ou 587/465
```

4. **Testar Configuração**:
```bash
# Teste rápido das configurações
python -c "from email_config import verificar_configuracoes; verificar_configuracoes()"

# Teste completo com envio de email
python -c "from email_config import testar_configuracao_email; testar_configuracao_email()"

# Ou execute o arquivo diretamente
python email_config.py
```

### 📨 Funcionalidades dos Emails

- **Monitoramento Contínuo**: Relatórios são enviados SEMPRE, independente da pontuação
- **HTML Rico**: Relatórios visuais com cores, gráficos e estatísticas
- **Texto Simples**: Fallback para clientes que não suportam HTML
- **Controle de Frequência**: Cooldown configurável (padrão 15 minutos)
- **Classificação Automática**: Crítico (🔴), Atenção (🟡), Saudável (🟢)
- **Detalhes Completos**: Todas as verificações, métricas e recomendações
- **Timestamp no Assunto**: Facilita organização na caixa de entrada

### 🛡️ Segurança

- **Use senhas de app**, nunca suas senhas principais
- **Configure TLS/SSL** para criptografia
- **Limite destinatários** apenas para pessoas autorizadas
- **Teste primeiro** com sua conta pessoal

## �🛠️ Personalização

### Modificar Caminhos
Edite as listas de caminhos no código para corresponder à sua instalação:

```python
# Logs
log_dirs = [
    "C:\\Program Files\\Apache Software Foundation\\Tomcat 10.1\\logs\\",
    "C:\\seu\\caminho\\tomcat\\logs\\",
]

# Configuração
config_paths = [
    "C:\\Program Files\\Apache Software Foundation\\Tomcat 10.1\\conf\\server.xml",
    "C:\\seu\\caminho\\tomcat\\conf\\server.xml",
]
```

### Adicionar Verificações
Crie novas funções seguindo o padrão:

```python
def check_sua_verificacao():
    """Descrição da sua verificação"""
    print("\n🔍 Verificando algo...")
    
    # Sua lógica aqui
    
    return True  # ou False se falhar
```

### Configurar Alertas
Modifique os thresholds nas funções:

```python
# CPU crítico em 80% (padrão)
if cpu_percent > 80:
    print(f"🔴 Uso de CPU CRÍTICO: {cpu_percent}%")
```

## 📝 Dependências

### Obrigatórias:
- **requests**: Para requisições HTTP
- **psutil**: Para informações do sistema e processos

### Opcionais:
- **smtplib2**: Para envio de emails (incluído no Python padrão)
- **email-validator**: Para validação de emails (opcional)

### Instalação:
```bash
# Instalação básica
pip install requests psutil

# OU usando uv
uv add requests psutil

# Com suporte a email (opcional)
pip install -e ".[email]"
```

## 🤝 Contribuindo

1. Faça um fork do projeto
2. Crie uma branch para sua feature
3. Commit suas mudanças
4. Push para a branch
5. Abra um Pull Request

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo LICENSE para detalhes.

## 🆘 Suporte

Para problemas ou sugestões:
1. Abra uma issue no GitHub
2. Descreva o problema detalhadamente
3. Inclua logs de erro se aplicável

Esta adição é muito boa porque:
- **uv é mais rápido** que pip tradicional
- **Melhor resolução de dependências**
- **Cache mais eficiente**
- **Compatível com o pyproject.toml** que já existe no projeto

### 💡 **Sugestões para Completar:**

Você pode querer criar um arquivo `requirements.txt` ou ajustar a seção para usar apenas o `pyproject.toml`:

```bash
# Opção 1: Usar apenas pyproject.toml (recomendado)
uv sync

# Opção 2: Se quiser criar requirements.txt
uv pip compile pyproject.toml -o requirements.txt
uv pip install -r requirements.txt
```
