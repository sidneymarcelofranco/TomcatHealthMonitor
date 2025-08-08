import os
import subprocess
import socket
import requests
import psutil
import time
import json
import re
from datetime import datetime, timedelta
import xml.etree.ElementTree as ET
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders

# Importar configurações de email
try:
    from email_config import *
except ImportError:
    EMAIL_ENABLED = False
    print("⚠️ Arquivo email_config.py não encontrado. Alertas por email desabilitados.")

# =====================================
# FUNÇÕES DE EMAIL
# =====================================

def verificar_cooldown_email():
    """Verifica se ainda está no período de cooldown para envio de email"""
    if not EMAIL_ENABLED:
        return False
    
    try:
        cooldown_file = "last_email_sent.txt"
        if os.path.exists(cooldown_file):
            with open(cooldown_file, 'r') as f:
                last_sent = float(f.read().strip())
            
            time_since_last = time.time() - last_sent
            if time_since_last < EMAIL_COOLDOWN:
                remaining = EMAIL_COOLDOWN - time_since_last
                print(f"⏱️ Email em cooldown. Próximo envio em {remaining/60:.1f} minutos")
                return True
        
        return False
    except Exception:
        return False

def marcar_email_enviado():
    """Marca o timestamp do último email enviado"""
    try:
        with open("last_email_sent.txt", 'w') as f:
            f.write(str(time.time()))
    except Exception:
        pass


def criar_html_email(results, score_percentage, status, recommendation, execution_time):
    """Gera o HTML formatado para o relatório de monitoramento do Tomcat"""

    # Determina cor e ícone de status
    if score_percentage >= 90:
        status_color = "#28a745"  # Verde
        status_icon = "🟢"
    elif score_percentage >= 75:
        status_color = "#ffc107"  # Amarelo
        status_icon = "🟡"
    elif score_percentage >= 50:
        status_color = "#fd7e14"  # Laranja
        status_icon = "🟠"
    else:
        status_color = "#dc3545"  # Vermelho
        status_icon = "🔴"

    # Agrupar verificações
    failed_checks = [check for check, result in results.items() if not result]
    passed_checks = [check for check, result in results.items() if result]

    html = f"""
    <!DOCTYPE html>
    <html lang="pt-BR">
    <head>
        <meta charset="UTF-8">
        <title>Relatório de Monitoramento - Tomcat</title>
        <style>
            body {{
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background-color: #f4f6f9;
                color: #333;
                margin: 0;
                padding: 0;
            }}
            .header {{
                background-color: {status_color};
                color: white;
                padding: 30px;
                text-align: center;
                border-radius: 0 0 10px 10px;
            }}
            .header h1 {{
                margin: 0;
                font-size: 28px;
            }}
            .status {{
                font-size: 20px;
                margin-top: 5px;
                font-weight: 500;
            }}
            .score {{
                font-size: 40px;
                margin-top: 10px;
                font-weight: bold;
            }}
            .timestamp {{
                font-size: 14px;
                margin-top: 8px;
                color: #f1f1f1;
            }}
            .container {{
                max-width: 900px;
                margin: 30px auto;
                background: white;
                border-radius: 10px;
                box-shadow: 0 4px 12px rgba(0,0,0,0.05);
                padding: 30px;
            }}
            .section {{
                margin-bottom: 30px;
            }}
            .section h2 {{
                font-size: 22px;
                margin-bottom: 15px;
                border-left: 4px solid #007bff;
                padding-left: 10px;
            }}
            .stats {{
                display: flex;
                justify-content: space-between;
                gap: 15px;
                text-align: center;
            }}
            .stat-item {{
                flex: 1;
                background-color: #f8f9fa;
                border-radius: 8px;
                padding: 15px;
                box-shadow: 0 2px 4px rgba(0,0,0,0.05);
            }}
            .stat-item .stat-number {{
                font-size: 28px;
                font-weight: bold;
                margin-bottom: 5px;
            }}
            .passed {{ color: #28a745; }}
            .failed {{ color: #dc3545; }}
            ul {{ padding-left: 20px; }}
            li {{ margin-bottom: 5px; }}
            table {{
                width: 100%;
                border-collapse: collapse;
                margin-top: 10px;
            }}
            th, td {{
                text-align: left;
                padding: 12px;
                border-bottom: 1px solid #eee;
            }}
            th {{
                background-color: #f1f1f1;
                font-weight: 600;
            }}
            .footer {{
                text-align: center;
                font-size: 12px;
                color: #888;
                margin-top: 40px;
                padding: 20px;
            }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>{status_icon} Relatório de Monitoramento - Tomcat</h1>
            <div class="status">{status}</div>
            <div class="score">{score_percentage:.1f}%</div>
            <div class="timestamp">Gerado em: {datetime.now().strftime('%d/%m/%Y às %H:%M:%S')}</div>
        </div>

        <div class="container">
            <div class="section">
                <div class="stats">
                    <div class="stat-item">
                        <div class="stat-number passed">{len(passed_checks)}</div>
                        <div>Verificações Aprovadas</div>
                    </div>
                    <div class="stat-item">
                        <div class="stat-number failed">{len(failed_checks)}</div>
                        <div>Falhas Detectadas</div>
                    </div>
                    <div class="stat-item">
                        <div class="stat-number">{execution_time:.1f}s</div>
                        <div>Tempo de Execução</div>
                    </div>
                </div>
            </div>

            <div class="section">
                <h2>📊 Resumo Executivo</h2>
                <p><strong>Status Geral:</strong> {status}</p>
                <p><strong>Pontuação Obtida:</strong> {score_percentage:.1f}%</p>
                <p><strong>Recomendação:</strong> {recommendation}</p>
                <p><strong>Próxima Verificação:</strong> em {EMAIL_COOLDOWN//60} minutos</p>
            </div>

            <div class="section">
                <h2>✅ Verificações Bem-Sucedidas ({len(passed_checks)})</h2>
                <ul>
    """

    for check in passed_checks:
        html += f"<li class='passed'>✅ {check.replace('_', ' ').title()}</li>"

    html += "</ul></div>"

    if failed_checks:
        html += f"""
            <div class="section">
                <h2>❌ Verificações com Falha ({len(failed_checks)})</h2>
                <ul>
        """
        for check in failed_checks:
            html += f"<li class='failed'>❌ {check.replace('_', ' ').title()}</li>"
        html += "</ul></div>"

    html += f"""
            <div class="section">
                <h2>📋 Detalhamento das Verificações</h2>
                <table>
                    <tr>
                        <th>Verificação</th>
                        <th>Status</th>
                        <th>Resultado</th>
                    </tr>
    """

    for check, result in results.items():
        status_emoji = "✅" if result else "❌"
        status_text = "Aprovada" if result else "Com Falha"
        status_class = "passed" if result else "failed"

        html += f"""
                    <tr>
                        <td>{check.replace('_', ' ').title()}</td>
                        <td class="{status_class}">{status_emoji}</td>
                        <td class="{status_class}">{status_text}</td>
                    </tr>
        """

    html += f"""
                </table>
            </div>

            <div class="footer">
                Este e-mail foi gerado automaticamente pelo sistema de monitoramento do Tomcat.<br>
                Para mais informações, consulte a documentação oficial ou entre em contato com o administrador responsável.
            </div>
        </div>
    </body>
    </html>
    """

    return html

    """Cria o HTML do email com os resultados"""
    
    # Determinar cor baseada no status
    if score_percentage >= 90:
        status_color = "#28a745"  # Verde
        status_icon = "🟢"
    elif score_percentage >= 75:
        status_color = "#ffc107"  # Amarelo
        status_icon = "🟡"
    elif score_percentage >= 50:
        status_color = "#fd7e14"  # Laranja
        status_icon = "🟠"
    else:
        status_color = "#dc3545"  # Vermelho
        status_icon = "🔴"
    
    # Verificações que falharam
    failed_checks = [check for check, result in results.items() if not result]
    passed_checks = [check for check, result in results.items() if result]
    
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <style>
            body {{ font-family: Arial, sans-serif; margin: 20px; line-height: 1.6; }}
            .header {{ background-color: {status_color}; color: white; padding: 25px; border-radius: 10px; text-align: center; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }}
            .content {{ padding: 20px; }}
            .status {{ font-size: 28px; font-weight: bold; }}
            .score {{ font-size: 42px; font-weight: bold; margin: 15px 0; }}
            .section {{ margin: 25px 0; padding: 20px; border-left: 5px solid #007bff; background-color: #f8f9fa; border-radius: 5px; }}
            .failed {{ color: #dc3545; font-weight: bold; }}
            .passed {{ color: #28a745; font-weight: bold; }}
            .info {{ background-color: #e9ecef; padding: 15px; border-radius: 5px; margin: 15px 0; }}
            .stats {{ display: flex; justify-content: space-around; margin: 20px 0; }}
            .stat-item {{ text-align: center; padding: 15px; background-color: white; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
            .stat-number {{ font-size: 24px; font-weight: bold; }}
            table {{ width: 100%; border-collapse: collapse; margin: 15px 0; }}
            th, td {{ padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }}
            th {{ background-color: #f2f2f2; font-weight: bold; }}
            .footer {{ margin-top: 40px; padding: 20px; background-color: #f8f9fa; border-radius: 5px; font-size: 12px; color: #666; text-align: center; }}
            .timestamp {{ font-size: 14px; color: #888; margin-top: 10px; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>{status_icon} Relatório de Monitoramento - Tomcat</h1>
            <div class="status">{status}</div>
            <div class="score">{score_percentage:.1f}%</div>
            <div class="timestamp">Gerado em: {datetime.now().strftime('%d/%m/%Y às %H:%M:%S')}</div>
        </div>
        
        <div class="content">
            <div class="stats">
                <div class="stat-item">
                    <div class="stat-number passed">{len(passed_checks)}</div>
                    <div>Aprovadas</div>
                </div>
                <div class="stat-item">
                    <div class="stat-number failed">{len(failed_checks)}</div>
                    <div>Com Problemas</div>
                </div>
                <div class="stat-item">
                    <div class="stat-number">{execution_time:.1f}s</div>
                    <div>Tempo Execução</div>
                </div>
            </div>
            
            <div class="section">
                <h2>📊 Resumo Executivo</h2>
                <p><strong>Status Geral:</strong> {status}</p>
                <p><strong>Pontuação:</strong> {score_percentage:.1f}%</p>
                <p><strong>Recomendação:</strong> {recommendation}</p>
                <p><strong>Próxima Verificação:</strong> Em {EMAIL_COOLDOWN//60} minutos (cooldown)</p>
            </div>
            
            <div class="section">
                <h2>✅ Verificações Aprovadas ({len(passed_checks)})</h2>
                <ul>
    """
    
    for check in passed_checks:
        html += f"<li class='passed'>✅ {check.replace('_', ' ').title()}</li>"
    
    html += "</ul></div>"
    
    if failed_checks:
        html += f"""
            <div class="section">
                <h2>❌ Verificações com Problemas ({len(failed_checks)})</h2>
                <ul>
        """
        for check in failed_checks:
            html += f"<li class='failed'>❌ {check.replace('_', ' ').title()}</li>"
        html += "</ul></div>"
    
    html += f"""
            <div class="section">
                <h2>📈 Detalhes das Verificações</h2>
                <table>
                    <tr>
                        <th>Verificação</th>
                        <th>Status</th>
                        <th>Resultado</th>
                    </tr>
    """
    
    for check, result in results.items():
        status_emoji = "✅" if result else "❌"
        status_text = "PASSOU" if result else "FALHOU"
        status_class = "passed" if result else "failed"
        
        html += f"""
                    <tr>
                        <td>{check.replace('_', ' ').title()}</td>
                        <td class="{status_class}">{status_emoji}</td>
                        <td class="{status_class}">{status_text}</td>
                    </tr>
        """
    
    html += f"""
                </table>
            </div>
        </div>
        
        <div class="footer">
            <p>Este relatório foi gerado automaticamente pelo sistema de monitoramento do Tomcat.</p>
            <p>Para mais informações ou suporte, consulte a documentação do sistema.</p>
        </div>
    </body>
    </html>
    """
    
    return html

def enviar_email_alerta(results, score_percentage, status, recommendation, execution_time):
    """Envia email com o relatório de monitoramento - SEMPRE envia para monitoramento contínuo"""
    
    if not EMAIL_ENABLED:
        print("📧 Email desabilitado na configuração")
        return False
    
    # NOVA LÓGICA: Sempre enviar email para monitoramento contínuo da aplicação
    # A frequência é controlada apenas pelo cooldown, não pela pontuação
    
    print(f"📧 Preparando relatório de monitoramento (Score: {score_percentage:.1f}%)")
    
    # Verificar cooldown (ainda válido para evitar spam)
    if verificar_cooldown_email():
        return False
    
    try:
        print("📧 Gerando email de relatório de saúde...")
        
        # Criar mensagem
        msg = MIMEMultipart('alternative')
        
        # Definir assunto baseado no status (sempre informativo para monitoramento)
        if score_percentage < 50:
            urgency = "🔴 CRÍTICO"
            tipo_relatorio = "ALERTA"
        elif score_percentage < 75:
            urgency = "🟡 ATENÇÃO"
            tipo_relatorio = "AVISO"
        else:
            urgency = "🟢 SAUDÁVEL"
            tipo_relatorio = "RELATÓRIO"
        
        # Incluir timestamp no assunto para facilitar organização
        timestamp = datetime.now().strftime('%d/%m %H:%M')
        subject = f"{EMAIL_SUBJECT_PREFIX} {tipo_relatorio} - {urgency} ({score_percentage:.1f}%) - {timestamp}"
        
        msg['Subject'] = subject
        msg['From'] = EMAIL_FROM
        msg['To'] = ', '.join(EMAIL_TO)
        
        # Criar versão texto simples mais detalhada para monitoramento
        failed_count = sum(1 for result in results.values() if not result)
        passed_count = sum(1 for result in results.values() if result)
        
        text_content = f"""
📊 RELATÓRIO DE MONITORAMENTO - TOMCAT HEALTH CHECK
=================================================

🏥 RESUMO EXECUTIVO
Status Geral: {status}
Pontuação: {score_percentage:.1f}%
Tipo de Relatório: {tipo_relatorio}
Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Tempo de Execução: {execution_time:.2f}s

📈 ESTATÍSTICAS
✅ Verificações Aprovadas: {passed_count}
❌ Verificações com Problemas: {failed_count}
📋 Total de Verificações: {len(results)}

💡 RECOMENDAÇÃO
{recommendation}

🔍 DETALHES DAS VERIFICAÇÕES
"""
        
        # Adicionar detalhes de cada verificação
        for check, result in results.items():
            status_emoji = "✅" if result else "❌"
            check_name = check.replace('_', ' ').title()
            text_content += f"{status_emoji} {check_name}\n"
        
        if failed_count > 0:
            text_content += f"\n⚠️ VERIFICAÇÕES QUE REQUEREM ATENÇÃO:\n"
            for check, result in results.items():
                if not result:
                    text_content += f"• {check.replace('_', ' ').title()}\n"
        
        text_content += f"""
        
📧 INFORMAÇÕES DO RELATÓRIO
Este é um relatório automático de monitoramento contínuo.
Frequência: Controlada por cooldown ({EMAIL_COOLDOWN//60} minutos)
Sistema: Tomcat Health Monitor v1.0

Para mais informações, consulte os logs do sistema ou execute o monitoramento manualmente.
        """
        
        # Criar versão HTML
        html_content = criar_html_email(results, score_percentage, status, recommendation, execution_time)
        
        # Anexar ambas as versões
        part1 = MIMEText(text_content, 'plain', 'utf-8')
        part2 = MIMEText(html_content, 'html', 'utf-8')
        
        msg.attach(part1)
        msg.attach(part2)
        
        # Conectar e enviar
        print("📧 Conectando ao servidor SMTP...")
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        
        if SMTP_USE_TLS:
            server.starttls()
        
        server.login(SMTP_USERNAME, SMTP_PASSWORD)
        
        print(f"📧 Enviando email para {len(EMAIL_TO)} destinatário(s)...")
        text = msg.as_string()
        server.sendmail(EMAIL_FROM, EMAIL_TO, text)
        server.quit()
        
        print("✅ Email enviado com sucesso!")
        marcar_email_enviado()
        return True
        
    except Exception as e:
        print(f"❌ Erro ao enviar email: {e}")
        print("💡 Verifique as configurações em email_config.py")
        return False

# =====================================
# FUNÇÕES DE VERIFICAÇÃO
# =====================================

def check_cpu_memory():
    """Verifica uso de CPU e memória com alertas"""
    print("🔍 Verificando uso de CPU e memória...")
    
    try:
        # CPU
        cpu_percent = psutil.cpu_percent(interval=1)
        if cpu_percent > 90:  # Tornado mais tolerante
            print(f"🔴 Uso de CPU CRÍTICO: {cpu_percent}%")
            return False
        elif cpu_percent > 75:  # Ajustado threshold
            print(f"🟡 Uso de CPU ALTO: {cpu_percent}%")
        else:
            print(f"🟢 Uso de CPU: {cpu_percent}%")
        
        # Memória
        memory = psutil.virtual_memory()
        if memory.percent > 90:  # Tornado mais tolerante
            print(f"🔴 Uso de memória CRÍTICO: {memory.percent}% ({memory.used // (1024**3)} GB usado de {memory.total // (1024**3)} GB total)")
            return False
        elif memory.percent > 80:  # Ajustado threshold
            print(f"🟡 Uso de memória ALTO: {memory.percent}% ({memory.used // (1024**3)} GB usado de {memory.total // (1024**3)} GB total)")
        else:
            print(f"🟢 Uso de memória: {memory.percent}% ({memory.used // (1024**3)} GB usado de {memory.total // (1024**3)} GB total)")
        
        # Load average (apenas no Linux/Unix)
        if hasattr(os, 'getloadavg'):
            load_avg = os.getloadavg()
            print(f"📊 Load average: {load_avg[0]:.2f}, {load_avg[1]:.2f}, {load_avg[2]:.2f}")
        
        # Retorna true apenas se ambos CPU e memória estão em níveis aceitáveis
        return cpu_percent <= 90 and memory.percent <= 90
        
    except Exception as e:
        print(f"⚠️ Erro ao verificar CPU/Memória: {e}")
        return True  # Não falha se há erro na verificação

def check_disk_space():
    """Verifica espaço em disco com alertas"""
    print("\n💾 Verificando espaço em disco...")
    critical_issues = 0
    checked_disks = 0
    
    for part in psutil.disk_partitions():
        try:
            usage = psutil.disk_usage(part.mountpoint)
            checked_disks += 1
            
            if usage.percent > 95:  # Tornado mais tolerante
                print(f"🔴 {part.device} - CRÍTICO: {usage.percent}% usado ({usage.free // (1024**3)} GB livres)")
                critical_issues += 1
            elif usage.percent > 85:  # Ajustado threshold
                print(f"🟡 {part.device} - ALTO: {usage.percent}% usado ({usage.free // (1024**3)} GB livres)")
            else:
                print(f"🟢 {part.device} - {usage.percent}% usado ({usage.free // (1024**3)} GB livres)")
        except (PermissionError, OSError) as e:
            print(f"⚪ {part.device} - Não foi possível verificar: {str(e)[:50]}...")
        except Exception as e:
            print(f"⚠️ {part.device} - Erro inesperado: {str(e)[:50]}...")
    
    if checked_disks == 0:
        print("⚪ Nenhum disco pôde ser verificado")
        return True  # Não falha se não conseguiu verificar
    
    # Só falha se mais de 50% dos discos estão críticos
    return critical_issues <= (checked_disks * 0.5)

def check_tomcat_process():
    """Verifica processo do Tomcat com detalhes"""
    print("\n🧩 Verificando processo do Tomcat...")
    found_processes = []
    
    for proc in psutil.process_iter(['pid', 'name', 'username', 'create_time', 'memory_info', 'cpu_percent']):
        try:
            if "tomcat" in proc.info['name'].lower() or "java" in proc.info['name'].lower():
                # Verificar se é realmente Tomcat verificando argumentos da linha de comando
                cmdline = proc.cmdline()
                if any("tomcat" in arg.lower() or "catalina" in arg.lower() for arg in cmdline):
                    uptime = datetime.now() - datetime.fromtimestamp(proc.info['create_time'])
                    memory_mb = proc.info['memory_info'].rss / (1024 * 1024)
                    
                    print(f"✅ Tomcat encontrado:")
                    print(f"   PID: {proc.info['pid']}")
                    print(f"   Usuário: {proc.info.get('username', 'N/A')}")
                    print(f"   Uptime: {str(uptime).split('.')[0]}")
                    print(f"   Memória: {memory_mb:.1f} MB")
                    print(f"   CPU: {proc.cpu_percent()}%")
                    
                    found_processes.append(proc)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    
    if not found_processes:
        print("❌ Processo do Tomcat não encontrado.")
        return False
    
    return True

def check_port(port=8080):
    """Verifica se a porta está aberta e responsiva"""
    print(f"\n🌐 Verificando porta {port}...")
    
    # Teste básico de conexão
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(5)
        result = sock.connect_ex(('127.0.0.1', port))
        if result == 0:
            print(f"✅ Porta {port} está aberta.")
        else:
            print(f"❌ Porta {port} não está acessível.")
            return False
    
    # Teste de tempo de resposta
    start_time = time.time()
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(2)
            sock.connect(('127.0.0.1', port))
            response_time = (time.time() - start_time) * 1000
            
            if response_time > 1000:
                print(f"🟡 Tempo de resposta da porta: {response_time:.2f}ms (lento)")
            else:
                print(f"🟢 Tempo de resposta da porta: {response_time:.2f}ms")
    except socket.timeout:
        print("🔴 Timeout ao conectar na porta")
        return False
    except Exception as e:
        print(f"⚠️ Erro ao testar resposta da porta: {e}")
    
    return True

def check_multiple_ports():
    """Verifica múltiplas portas do Tomcat"""
    print("\n🔌 Verificando portas do Tomcat...")
    ports_to_check = [8080, 8443, 8009, 8005]  # HTTP, HTTPS, AJP, Shutdown
    results = {}
    
    for port in ports_to_check:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(3)
            result = sock.connect_ex(('127.0.0.1', port))
            if result == 0:
                print(f"✅ Porta {port} aberta")
                results[port] = True
            else:
                print(f"⚪ Porta {port} fechada (pode ser normal)")
                results[port] = False
    
    return results

def check_tomcat_response():
    """Testa resposta HTTP do Tomcat com métricas detalhadas"""
    print("\n📡 Testando resposta do Tomcat...")
    
    urls_to_test = [
        ("http://localhost:8080", "Página principal"),
        ("http://localhost:8080/manager/text/list", "Manager (se habilitado)"),
        ("http://localhost:8080/docs", "Documentação")
    ]
    
    results = []
    
    for url, description in urls_to_test:
        try:
            start_time = time.time()
            response = requests.get(url, timeout=10, allow_redirects=False)
            response_time = (time.time() - start_time) * 1000
            
            if response.status_code == 200:
                print(f"✅ {description}: Status {response.status_code} ({response_time:.2f}ms)")
                results.append(True)
            elif response.status_code in [401, 403]:
                print(f"🟡 {description}: Status {response.status_code} (autenticação necessária)")
                results.append(True)
            elif response.status_code == 404:
                print(f"⚪ {description}: Status {response.status_code} (não encontrado - pode ser normal)")
                results.append(True)
            else:
                print(f"🟡 {description}: Status {response.status_code}")
                results.append(False)
                
        except requests.exceptions.ConnectTimeout:
            print(f"🔴 {description}: Timeout de conexão")
            results.append(False)
        except requests.exceptions.ReadTimeout:
            print(f"🔴 {description}: Timeout de leitura")
            results.append(False)
        except requests.exceptions.ConnectionError:
            print(f"❌ {description}: Erro de conexão")
            results.append(False)
        except requests.exceptions.RequestException as e:
            print(f"❌ {description}: Erro na requisição - {e}")
            results.append(False)
    
    return any(results)

def check_tomcat_manager():
    """Verifica se o Tomcat Manager está disponível"""
    print("\n🛠️ Verificando Tomcat Manager...")
    
    try:
        response = requests.get("http://localhost:8080/manager/text/list", timeout=5)
        if response.status_code == 401:
            print("🟡 Manager disponível mas requer autenticação")
            return True
        elif response.status_code == 200:
            print("✅ Manager disponível e acessível")
            return True
        else:
            print(f"🟡 Manager responde com status {response.status_code}")
            return False
    except requests.exceptions.RequestException:
        print("⚪ Manager não disponível (pode estar desabilitado)")
        return False

import os
import glob

def check_logs(log_dir=None):
    """Analisa logs do Tomcat em busca de erros e problemas"""
    print(f"\n🧾 Analisando logs do Tomcat...")
    
    # Lista de diretórios para procurar logs
    potential_log_dirs = [
        "C:\\Program Files\\Apache Software Foundation\\Tomcat 10.1\\logs\\",
        "C:\\Program Files\\Apache Software Foundation\\Tomcat 9.0\\logs\\",
        "C:\\apache-tomcat\\logs\\",
        "C:\\tomcat\\logs\\",
        "D:\\apache-tomcat\\logs\\",
        "/opt/tomcat/logs/",
        "/var/lib/tomcat/logs/",
        "/var/log/tomcat/",
        "/usr/share/tomcat/logs/"
    ]
    
    if log_dir:
        potential_log_dirs.insert(0, log_dir)
    
    # Tentar descobrir diretório de logs através de processos
    try:
        for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
            try:
                if 'java' in proc.info['name'].lower():
                    cmdline = proc.info.get('cmdline', [])
                    for arg in cmdline:
                        if 'catalina.home' in arg or 'catalina.base' in arg:
                            if '=' in arg:
                                tomcat_path = arg.split('=')[1]
                                potential_log_dir = os.path.join(tomcat_path, 'logs')
                                if potential_log_dir not in potential_log_dirs:
                                    potential_log_dirs.insert(0, potential_log_dir)
            except (psutil.NoSuchProcess, psutil.AccessDenied, TypeError):
                continue
    except Exception:
        pass
    
    # Procurar pelo primeiro diretório que existe
    working_log_dir = None
    for dir_path in potential_log_dirs:
        if os.path.isdir(dir_path):
            working_log_dir = dir_path
            break
    
    if not working_log_dir:
        print("⚪ Nenhum diretório de logs encontrado")
        print("   💡 Diretórios verificados:")
        for dir_path in potential_log_dirs[:5]:
            print(f"   📁 {dir_path}")
        return True  # Não considera falha se não encontrar logs
    
    print(f"📂 Verificando logs em: {working_log_dir}")
    
    try:
        # Padrões de logs relevantes (mais flexível)
        patterns = [
            "catalina.*.log",
            "catalina.out",
            "localhost.*.log", 
            "localhost_access_log.*.txt",
            "manager.*.log",
            "host-manager.*.log",
            "commons-daemon.*.log",
            "*.log"  # Fallback para qualquer log
        ]

        # Buscar arquivos
        log_files = []
        for pattern in patterns:
            found_files = glob.glob(os.path.join(working_log_dir, pattern))
            log_files.extend(found_files)
        
        # Remover duplicatas e ordenar
        log_files = list(set(log_files))
        
        if not log_files:
            # Listar todos os arquivos no diretório
            try:
                all_files = os.listdir(working_log_dir)
                print(f"⚪ Nenhum arquivo de log padrão encontrado, mas existem {len(all_files)} arquivos:")
                for file in all_files[:5]:  # Mostrar apenas os primeiros 5
                    print(f"   📄 {file}")
                if len(all_files) > 5:
                    print(f"   📄 ... e mais {len(all_files) - 5} arquivos")
                return True  # Não considera falha
            except Exception:
                print("⚪ Não foi possível listar arquivos no diretório")
                return True

        # Ordenar por data de modificação (mais recentes primeiro)
        log_files.sort(key=os.path.getmtime, reverse=True)

        critical_errors = 0
        total_files_checked = 0
        
        # Analisar os logs mais recentes (máximo 3)
        for log_file in log_files[:3]:
            try:
                file_name = os.path.basename(log_file)
                print(f"\n📄 Analisando: {file_name}")
                total_files_checked += 1
                
                try:
                    with open(log_file, 'r', encoding='utf-8') as file:
                        lines = file.readlines()
                except UnicodeDecodeError:
                    with open(log_file, 'r', encoding='latin1') as file:
                        lines = file.readlines()
                
                if not lines:
                    print("   ⚪ Arquivo vazio")
                    continue
                
                # Analisar últimas linhas (ou todas se o arquivo é pequeno)
                recent_lines = lines[-200:] if len(lines) > 200 else lines
                
                # Buscar por diferentes tipos de problemas
                severe_errors = sum(1 for line in recent_lines if any(keyword in line.upper() 
                                  for keyword in ['SEVERE', 'FATAL', 'ERROR']))
                warnings = sum(1 for line in recent_lines if any(keyword in line.upper() 
                              for keyword in ['WARN', 'WARNING']))
                
                if severe_errors > 10:  # Só considera crítico se muitos erros
                    print(f"🔴 {severe_errors} erros graves encontrados")
                    critical_errors += 1
                    
                    # Mostrar apenas alguns dos últimos erros mais críticos
                    critical_lines = [line for line in recent_lines[-50:] 
                                    if any(keyword in line.upper() 
                                          for keyword in ['SEVERE', 'FATAL', 'ERROR'])]
                    
                    for line in critical_lines[-3:]:  # Últimos 3 erros
                        print(f"   ❌ {line.strip()[:100]}...")
                        
                elif severe_errors > 0:
                    print(f"🟡 {severe_errors} erros encontrados (não críticos)")
                    
                if warnings > 20:  # Muitos warnings podem indicar problemas
                    print(f"🟡 {warnings} avisos encontrados")
                elif warnings > 0:
                    print(f"⚪ {warnings} avisos encontrados (normal)")
                
                if severe_errors == 0 and warnings == 0:
                    print("✅ Nenhum erro ou aviso encontrado")
                elif severe_errors == 0:
                    print("✅ Nenhum erro grave encontrado")
                    
            except Exception as e:
                print(f"   ⚠️ Erro ao ler arquivo {os.path.basename(log_file)}: {str(e)[:50]}...")
                continue
        
        print(f"\n📊 Resumo da análise de logs:")
        print(f"   📁 Arquivos verificados: {total_files_checked}")
        print(f"   🔴 Arquivos com erros críticos: {critical_errors}")
        
        # Só considera falha se mais da metade dos arquivos tem erros críticos
        return critical_errors <= (total_files_checked * 0.5)

    except Exception as e:
        print(f"⚠️ Erro geral ao analisar logs: {e}")
        return True  # Não considera falha se há erro na análise

def check_jvm_memory():
    """Verifica uso de memória da JVM se possível"""
    print("\n☕ Verificando memória da JVM...")
    
    try:
        java_processes = []
        
        # Procura por processos Java de várias formas
        for proc in psutil.process_iter(['pid', 'name', 'memory_info', 'cmdline']):
            try:
                proc_name = proc.info['name'].lower()
                cmdline = proc.info.get('cmdline', [])
                cmdline_str = ' '.join(cmdline).lower()
                
                # Verifica se é um processo Java/Tomcat
                is_java = any([
                    'java' in proc_name,
                    'javaw' in proc_name,
                    'java.exe' in proc_name,
                    'javaw.exe' in proc_name
                ])
                
                is_tomcat = any([
                    'tomcat' in cmdline_str,
                    'catalina' in cmdline_str,
                    'bootstrap' in cmdline_str,
                    'org.apache.catalina' in cmdline_str
                ])
                
                if is_java and (is_tomcat or len([arg for arg in cmdline if 'tomcat' in arg.lower()]) > 0):
                    memory_mb = proc.info['memory_info'].rss / (1024 * 1024)
                    
                    # Tentar extrair configurações de memória da linha de comando
                    xmx = None
                    xms = None
                    for arg in cmdline:
                        if arg.startswith('-Xmx'):
                            xmx = arg[4:]
                        elif arg.startswith('-Xms'):
                            xms = arg[4:]
                    
                    print(f"✅ JVM encontrada:")
                    print(f"   📊 PID: {proc.info['pid']}")
                    print(f"   📊 Uso atual de memória: {memory_mb:.1f} MB")
                    if xmx:
                        print(f"   ⚙️ Heap máximo configurado: {xmx}")
                    if xms:
                        print(f"   ⚙️ Heap inicial configurado: {xms}")
                    
                    java_processes.append(proc)
                
            except (psutil.NoSuchProcess, psutil.AccessDenied, TypeError):
                continue
        
        if java_processes:
            return True
        else:
            # Tentativa alternativa: procurar qualquer processo Java
            for proc in psutil.process_iter(['pid', 'name', 'memory_info']):
                try:
                    if 'java' in proc.info['name'].lower():
                        memory_mb = proc.info['memory_info'].rss / (1024 * 1024)
                        print(f"⚪ Processo Java encontrado (pode ser Tomcat):")
                        print(f"   📊 PID: {proc.info['pid']}")
                        print(f"   📊 Uso de memória: {memory_mb:.1f} MB")
                        return True
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            
            print("⚪ Nenhum processo Java/Tomcat encontrado")
            print("   💡 Isso é normal se o Tomcat não estiver rodando ou estiver em outro nome")
            return True  # Não considera falha se não encontrar
        
    except Exception as e:
        print(f"⚠️ Erro ao verificar JVM: {e}")
        return True  # Não considera falha se há erro

def check_tomcat_config():
    """Verifica configurações básicas do Tomcat"""
    print("\n⚙️ Verificando configurações do Tomcat...")
    
    # Lista expandida de caminhos possíveis
    config_paths = [
        "C:\\Program Files\\Apache Software Foundation\\Tomcat 10.1\\conf\\server.xml",
        "C:\\Program Files\\Apache Software Foundation\\Tomcat 9.0\\conf\\server.xml",
        "C:\\Program Files\\Apache Software Foundation\\Tomcat 8.5\\conf\\server.xml",
        "C:\\apache-tomcat\\conf\\server.xml",
        "C:\\tomcat\\conf\\server.xml",
        "D:\\apache-tomcat\\conf\\server.xml",
        "D:\\tomcat\\conf\\server.xml",
        "/opt/tomcat/conf/server.xml",
        "/var/lib/tomcat/conf/server.xml",
        "/usr/share/tomcat/conf/server.xml",
        "/etc/tomcat/server.xml"
    ]
    
    # Tentar descobrir dinamicamente através de processos
    try:
        for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
            try:
                if 'java' in proc.info['name'].lower():
                    cmdline = proc.info.get('cmdline', [])
                    for arg in cmdline:
                        if 'catalina.home' in arg or 'catalina.base' in arg:
                            # Extrair caminho do Tomcat
                            if '=' in arg:
                                tomcat_path = arg.split('=')[1]
                                potential_config = os.path.join(tomcat_path, 'conf', 'server.xml')
                                if potential_config not in config_paths:
                                    config_paths.insert(0, potential_config)
            except (psutil.NoSuchProcess, psutil.AccessDenied, TypeError):
                continue
    except Exception:
        pass
    
    server_xml = None
    for path in config_paths:
        if os.path.exists(path):
            server_xml = path
            break
    
    if not server_xml:
        print("⚪ Arquivo server.xml não encontrado nos caminhos padrão")
        print("   💡 Caminhos verificados:")
        for path in config_paths[:5]:  # Mostrar apenas os 5 primeiros
            print(f"   📁 {path}")
        print("   📁 ... e outros")
        return True  # Não considera falha se não encontrar
    
    try:
        print(f"📋 Analisando: {server_xml}")
        
        with open(server_xml, 'r', encoding='utf-8') as file:
            content = file.read()
        
        # Verificações básicas de segurança (agora mais tolerantes)
        warnings = []
        good_configs = []
        
        if 'autoDeploy="true"' in content:
            warnings.append("🟡 Auto-deploy habilitado (considere desabilitar em produção)")
        else:
            good_configs.append("✅ Auto-deploy configurado adequadamente")
        
        if 'unpackWARs="true"' in content:
            warnings.append("🟡 Unpacking de WARs habilitado")
        
        if 'Server port="8005"' in content and 'SHUTDOWN' in content:
            warnings.append("🟡 Porta de shutdown padrão detectada (8005)")
        
        # Verificar conectores
        if 'protocol="HTTP/1.1"' in content or 'Connector port="8080"' in content:
            good_configs.append("✅ Conector HTTP configurado")
        
        if 'protocol="org.apache.coyote.http11.Http11AprProtocol"' in content:
            good_configs.append("✅ Conector APR configurado")
        
        if 'redirectPort="8443"' in content:
            good_configs.append("✅ Redirecionamento HTTPS configurado")
        
        # Mostrar resultados
        for config in good_configs:
            print(f"   {config}")
            
        if warnings:
            print(f"   💭 Avisos encontrados:")
            for warning in warnings:
                print(f"      {warning}")
        
        if not warnings:
            print("✅ Configurações básicas parecem adequadas")
        
        # Só considera falha se não conseguiu analisar o arquivo
        return True
        
    except UnicodeDecodeError:
        try:
            with open(server_xml, 'r', encoding='latin1') as file:
                content = file.read()
            print("✅ Arquivo server.xml encontrado e lido (encoding latin1)")
            return True
        except Exception as e:
            print(f"⚠️ Erro ao ler server.xml: {e}")
            return True
    except Exception as e:
        print(f"⚠️ Erro ao analisar server.xml: {e}")
        return True

def check_webapps():
    """Verifica aplicações implantadas"""
    print("\n🌐 Verificando aplicações implantadas...")
    
    webapps_paths = [
        "C:\\Program Files\\Apache Software Foundation\\Tomcat 10.1\\webapps",
        "C:\\apache-tomcat\\webapps",
        "/opt/tomcat/webapps",
        "/var/lib/tomcat/webapps"
    ]
    
    webapps_dir = None
    for path in webapps_paths:
        if os.path.exists(path):
            webapps_dir = path
            break
    
    if not webapps_dir:
        print("⚪ Diretório webapps não encontrado")
        return True
    
    try:
        apps = [d for d in os.listdir(webapps_dir) 
                if os.path.isdir(os.path.join(webapps_dir, d))]
        
        if not apps:
            print("⚪ Nenhuma aplicação encontrada")
        else:
            print(f"📱 {len(apps)} aplicação(ões) encontrada(s):")
            for app in apps:
                app_path = os.path.join(webapps_dir, app)
                size = sum(os.path.getsize(os.path.join(dirpath, filename))
                          for dirpath, dirnames, filenames in os.walk(app_path)
                          for filename in filenames) / (1024 * 1024)
                print(f"   📦 {app} ({size:.1f} MB)")
        
        return True
        
    except Exception as e:
        print(f"⚠️ Erro ao verificar webapps: {e}")
        return True

def check_security():
    """Verificações básicas de segurança"""
    print("\n🔒 Verificações de segurança...")
    
    security_score = 0
    total_checks = 4
    
    # 1. Verificar se manager está protegido
    try:
        response = requests.get("http://localhost:8080/manager/html", timeout=5)
        if response.status_code == 401:
            print("✅ Manager protegido por autenticação")
            security_score += 1
        elif response.status_code == 404:
            print("✅ Manager não encontrado (possivelmente removido)")
            security_score += 1
        else:
            print("🔴 Manager pode estar desprotegido")
    except requests.exceptions.RequestException:
        print("✅ Manager inacessível (bom para segurança)")
        security_score += 1
    
    # 2. Verificar porta de shutdown
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(2)
        result = sock.connect_ex(('127.0.0.1', 8005))
        sock.close()
        
        if result != 0:
            print("✅ Porta de shutdown não acessível externamente")
            security_score += 1
        else:
            print("🟡 Porta de shutdown acessível (8005)")
    except:
        print("✅ Porta de shutdown protegida")
        security_score += 1
    
    # 3. Verificar headers de segurança
    try:
        response = requests.get("http://localhost:8080", timeout=5)
        headers = response.headers
        
        security_headers = ['X-Frame-Options', 'X-Content-Type-Options', 'X-XSS-Protection']
        present_headers = [h for h in security_headers if h in headers]
        
        if len(present_headers) > 0:
            print(f"✅ {len(present_headers)}/{len(security_headers)} headers de segurança presentes")
            security_score += 1
        else:
            print("🟡 Headers de segurança não detectados")
    except:
        print("⚪ Não foi possível verificar headers de segurança")
    
    # 4. Verificar versão do servidor
    try:
        response = requests.get("http://localhost:8080", timeout=5)
        server_header = response.headers.get('Server', '')
        
        if 'Apache-Coyote' in server_header and not any(v in server_header for v in ['1.0', '1.1', '6.0', '7.0']):
            print("✅ Versão do servidor parece atualizada")
            security_score += 1
        elif not server_header:
            print("✅ Header Server oculto")
            security_score += 1
        else:
            print(f"🟡 Header Server: {server_header}")
    except:
        print("⚪ Não foi possível verificar versão do servidor")
    
    print(f"🛡️ Pontuação de segurança: {security_score}/{total_checks}")
    return security_score >= total_checks * 0.75






def main():
    """Executa checklist completo de saúde do Tomcat"""
    print("🚀 Iniciando verificação COMPLETA de saúde do servidor Tomcat...\n")
    print("=" * 80)
    
    # Dicionário para armazenar resultados
    results = {}
    start_time = time.time()
    
    # Executar todas as verificações
    print("\n🎯 VERIFICAÇÕES DE SISTEMA")
    print("-" * 40)
    results['cpu_memory'] = check_cpu_memory()
    results['disk_space'] = check_disk_space()
    results['jvm_memory'] = check_jvm_memory()
    
    print("\n🎯 VERIFICAÇÕES DE PROCESSO")
    print("-" * 40)
    results['tomcat_process'] = check_tomcat_process()
    
    print("\n🎯 VERIFICAÇÕES DE REDE")
    print("-" * 40)
    results['main_port'] = check_port()
    port_results = check_multiple_ports()
    results['http_response'] = check_tomcat_response()
    results['manager'] = check_tomcat_manager()
    
    print("\n🎯 VERIFICAÇÕES DE CONFIGURAÇÃO")
    print("-" * 40)
    results['config'] = check_tomcat_config()
    results['webapps'] = check_webapps()
    
    print("\n🎯 VERIFICAÇÕES DE LOGS")
    print("-" * 40)
    results['logs'] = check_logs()  # A função agora procura automaticamente
    
    print("\n🎯 VERIFICAÇÕES DE SEGURANÇA")
    print("-" * 40)
    results['security'] = check_security()
    
    # Calcular pontuação geral
    print("\n" + "=" * 80)
    print("📊 RESUMO FINAL")
    print("=" * 80)
    
    total_checks = len(results)
    passed_checks = sum(1 for result in results.values() if result)
    score_percentage = (passed_checks / total_checks) * 100
    
    print(f"\n🎯 Verificações realizadas: {total_checks}")
    print(f"✅ Verificações aprovadas: {passed_checks}")
    print(f"❌ Verificações com problemas: {total_checks - passed_checks}")
    print(f"📈 Pontuação geral: {score_percentage:.1f}%")
    
    # Status geral baseado na pontuação
    if score_percentage >= 90:
        status = "🟢 EXCELENTE"
        recommendation = "Sistema funcionando perfeitamente!"
    elif score_percentage >= 75:
        status = "🟡 BOM"
        recommendation = "Sistema funcionando bem, alguns pontos de atenção."
    elif score_percentage >= 50:
        status = "🟠 ATENÇÃO"
        recommendation = "Sistema funcionando, mas requer monitoramento."
    else:
        status = "🔴 CRÍTICO"
        recommendation = "Sistema com problemas sérios, ação imediata necessária!"
    
    print(f"\n🏥 Status geral: {status}")
    print(f"💡 Recomendação: {recommendation}")
    
    # Detalhes das verificações falhadas
    failed_checks = [check for check, result in results.items() if not result]
    if failed_checks:
        print(f"\n⚠️ Verificações que falharam:")
        for check in failed_checks:
            print(f"   ❌ {check.replace('_', ' ').title()}")
    
    # Tempo total de execução
    execution_time = time.time() - start_time
    print(f"\n⏱️ Tempo total de execução: {execution_time:.2f} segundos")
    
    # Timestamp do relatório
    print(f"📅 Relatório gerado em: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Enviar relatório por email para monitoramento contínuo
    print("\n" + "=" * 80)
    print("📧 ENVIANDO RELATÓRIO DE MONITORAMENTO")
    print("=" * 80)
    
    if EMAIL_ENABLED:
        print("📊 Modo: Monitoramento contínuo (sempre envia relatório)")
        email_sent = enviar_email_alerta(results, score_percentage, status, recommendation, execution_time)
        if email_sent:
            print("✅ Relatório de monitoramento enviado por email!")
            print(f"📬 Destinatários: {', '.join(EMAIL_TO) if 'EMAIL_TO' in globals() else 'Configurados'}")
        else:
            print("⚪ Relatório não enviado (cooldown ativo ou erro)")
            print(f"💡 Próximo envio possível em {EMAIL_COOLDOWN//60} minutos")
    else:
        print("⚪ Envio de email desabilitado")
        print("💡 Para habilitar monitoramento por email:")
        print("   1. Configure o arquivo email_config.py")
        print("   2. Defina EMAIL_ENABLED = True")
        print("   3. Configure suas credenciais SMTP")
    
    print("\n" + "=" * 80)
    print("✅ Verificação e monitoramento concluídos.")
    
    return results

if __name__ == "__main__":
    main()
