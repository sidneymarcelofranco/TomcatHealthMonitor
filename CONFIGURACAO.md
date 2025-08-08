# 🔧 Configuração do Monitoramento

Este arquivo contém configurações para personalizar o comportamento do sistema de monitoramento.

## 📁 Caminhos Personalizados

Se o seu Tomcat está instalado em um local diferente, você pode editar os caminhos no arquivo `main.py`:

### Para Windows:
```python
# Adicione seus caminhos personalizados no início das listas:

# Logs
potential_log_dirs = [
    "C:\\SEU_CAMINHO\\tomcat\\logs\\",  # Adicione aqui
    "D:\\tomcat\\logs\\",               # Ou aqui
    # ... resto dos caminhos padrão
]

# Configuração
config_paths = [
    "C:\\SEU_CAMINHO\\tomcat\\conf\\server.xml",  # Adicione aqui
    # ... resto dos caminhos padrão
]

# Webapps  
webapps_paths = [
    "C:\\SEU_CAMINHO\\tomcat\\webapps",  # Adicione aqui
    # ... resto dos caminhos padrão
]
```

### Para Linux/Unix:
```python
# Adicione seus caminhos personalizados:

# Logs
potential_log_dirs = [
    "/home/usuario/tomcat/logs/",    # Adicione aqui
    "/opt/meu-tomcat/logs/",         # Ou aqui
    # ... resto dos caminhos padrão
]

# Configuração
config_paths = [
    "/home/usuario/tomcat/conf/server.xml",  # Adicione aqui
    # ... resto dos caminhos padrão
]
```

## ⚙️ Ajustar Thresholds (Limites)

Você pode tornar o monitoramento mais ou menos rigoroso editando os limites:

### CPU e Memória:
```python
# No método check_cpu_memory():
if cpu_percent > 90:      # Crítico (padrão: 90%)
if cpu_percent > 75:      # Alto (padrão: 75%)

if memory.percent > 90:   # Crítico (padrão: 90%)
if memory.percent > 80:   # Alto (padrão: 80%)
```

### Espaço em Disco:
```python
# No método check_disk_space():
if usage.percent > 95:    # Crítico (padrão: 95%)
if usage.percent > 85:    # Alto (padrão: 85%)
```

### Logs:
```python
# No método check_logs():
if severe_errors > 10:    # Crítico (padrão: 10 erros)
if warnings > 20:         # Muitos warnings (padrão: 20)
```

## 🚨 Personalizar Alertas

Para tornar o sistema mais ou menos sensível:

### Mais Rigoroso (Produção):
```python
# CPU/Memória críticos em 85%
if cpu_percent > 85:
if memory.percent > 85:

# Disco crítico em 90%
if usage.percent > 90:

# Qualquer erro é crítico
if severe_errors > 0:
```

### Mais Tolerante (Desenvolvimento):
```python
# CPU/Memória críticos em 95%
if cpu_percent > 95:
if memory.percent > 95:

# Disco crítico em 98%
if usage.percent > 98:

# Só critica com muitos erros
if severe_errors > 50:
```

## 🔍 Adicionar Novas Verificações

Para adicionar suas próprias verificações:

```python
def check_minha_verificacao():
    """Descrição da minha verificação"""
    print("\n🔍 Verificando minha funcionalidade...")
    
    try:
        # Sua lógica aqui
        resultado = fazer_verificacao()
        
        if resultado:
            print("✅ Verificação passou")
            return True
        else:
            print("❌ Verificação falhou")
            return False
            
    except Exception as e:
        print(f"⚠️ Erro na verificação: {e}")
        return True  # Não falha se há erro
        
# Adicionar na função main():
results['minha_verificacao'] = check_minha_verificacao()
```

## 📊 Modificar Sistema de Pontuação

Para ajustar como a pontuação final é calculada:

```python
# Na função main(), você pode dar pesos diferentes:
weighted_results = {
    'cpu_memory': results['cpu_memory'] * 2,      # Peso 2x
    'disk_space': results['disk_space'] * 1.5,    # Peso 1.5x
    'logs': results['logs'] * 3,                  # Peso 3x (mais importante)
    # ... outros com peso normal (1x)
}

# Calcular pontuação ponderada
total_weight = sum(peso for peso in weighted_results.values())
passed_weight = sum(peso for check, peso in weighted_results.items() if results[check])
score_percentage = (passed_weight / total_weight) * 100
```

## 🌐 Portas Personalizadas

Se o seu Tomcat usa portas diferentes:

```python
# No método check_multiple_ports():
ports_to_check = [8080, 8443, 8009, 8005]  # Padrão

# Modificar para suas portas:
ports_to_check = [9080, 9443, 9009, 9005]  # Personalizado
```

## 📧 Adicionar Notificações

Para receber alertas por email ou outros meios:

```python
def enviar_alerta(mensagem, nivel='INFO'):
    """Envia alerta por email ou outro meio"""
    if nivel == 'CRITICAL':
        # Enviar email urgente
        # Enviar SMS
        # Slack, Discord, etc.
        pass

# Usar nas verificações:
if score_percentage < 50:
    enviar_alerta("Sistema Tomcat crítico!", 'CRITICAL')
elif score_percentage < 75:
    enviar_alerta("Sistema Tomcat com problemas", 'WARNING')
```

## 🕐 Execução Automática

### Windows (Task Scheduler):
```batch
# Criar arquivo .bat
@echo off
cd /d "C:\Users\sidne\Desktop\tomcat_monitoring"
C:/Users/sidne/Desktop/tomcat_monitoring/.venv/Scripts/python.exe main.py >> monitor.log 2>&1
```

### Linux (Cron):
```bash
# Adicionar ao crontab (crontab -e):
# Executar a cada 15 minutos
*/15 * * * * cd /path/to/tomcat_monitoring && python main.py >> monitor.log 2>&1

# Executar a cada hora
0 * * * * cd /path/to/tomcat_monitoring && python main.py >> monitor.log 2>&1
```

## 📈 Logging e Histórico

Para manter histórico das verificações:

```python
import json
from datetime import datetime

def salvar_resultado(results, score):
    """Salva resultado em arquivo JSON"""
    log_entry = {
        'timestamp': datetime.now().isoformat(),
        'score': score,
        'results': results,
        'status': 'CRITICAL' if score < 50 else 'WARNING' if score < 75 else 'OK'
    }
    
    try:
        with open('monitoring_history.json', 'a') as f:
            f.write(json.dumps(log_entry) + '\n')
    except Exception as e:
        print(f"Erro ao salvar histórico: {e}")

# Usar na função main():
salvar_resultado(results, score_percentage)
```
