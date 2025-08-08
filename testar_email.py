#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🧪 Script de Teste de Configuração de Email
==========================================

Este script permite testar facilmente as configurações de email
do sistema de monitoramento do Tomcat.

Uso:
    python testar_email.py
    
Ou execute funções específicas:
    python testar_email.py --verificar    # Só verifica configurações
    python testar_email.py --enviar       # Envia email de teste
"""

import sys
import os

def main():
    print("🧪 SISTEMA DE TESTE DE EMAIL - TOMCAT MONITOR")
    print("=" * 60)
    
    try:
        from email_config import (
            verificar_configuracoes, 
            testar_configuracao_email,
            EMAIL_ENABLED,
            SMTP_SERVER,
            SMTP_PORT,
            SMTP_USERNAME,
            EMAIL_TO
        )
    except ImportError as e:
        print("❌ Erro ao importar configurações de email:")
        print(f"   {e}")
        print("\n💡 Soluções:")
        print("   1. Verifique se o arquivo email_config.py existe")
        print("   2. Configure suas credenciais no email_config.py")
        return False
    
    # Verificar argumentos da linha de comando
    if len(sys.argv) > 1:
        if "--verificar" in sys.argv:
            return verificar_configuracoes()
        elif "--enviar" in sys.argv:
            return testar_configuracao_email()
        elif "--help" in sys.argv or "-h" in sys.argv:
            print(__doc__)
            return True
    
    # Menu interativo
    print(f"📧 Email habilitado: {'Sim' if EMAIL_ENABLED else 'Não'}")
    print(f"🌐 Servidor: {SMTP_SERVER}:{SMTP_PORT}")
    print(f"👤 Usuário: {SMTP_USERNAME}")
    print(f"📬 Destinatários: {len(EMAIL_TO)} configurado(s)")
    
    print("\n🎯 Escolha uma opção:")
    print("1. Verificar configurações (sem enviar email)")
    print("2. Enviar email de teste")
    print("3. Mostrar configurações detalhadas")
    print("4. Sair")
    
    while True:
        try:
            escolha = input("\n🔢 Digite sua escolha (1-4): ").strip()
            
            if escolha == "1":
                print("\n" + "="*50)
                return verificar_configuracoes()
                
            elif escolha == "2":
                print("\n" + "="*50)
                confirma = input("⚠️ Isso enviará um email real. Continuar? (s/N): ").strip().lower()
                if confirma in ['s', 'sim', 'y', 'yes']:
                    return testar_configuracao_email()
                else:
                    print("❌ Teste cancelado pelo usuário")
                    return False
                    
            elif escolha == "3":
                mostrar_configuracoes_detalhadas()
                
            elif escolha == "4":
                print("👋 Saindo...")
                return True
                
            else:
                print("❌ Opção inválida. Digite 1, 2, 3 ou 4.")
                
        except KeyboardInterrupt:
            print("\n\n👋 Saindo...")
            return True
        except Exception as e:
            print(f"❌ Erro: {e}")
            return False

def mostrar_configuracoes_detalhadas():
    """Mostra todas as configurações de email"""
    try:
        import email_config as config
        
        print("\n📋 CONFIGURAÇÕES DETALHADAS")
        print("=" * 40)
        print(f"EMAIL_ENABLED: {config.EMAIL_ENABLED}")
        print(f"SMTP_SERVER: {config.SMTP_SERVER}")
        print(f"SMTP_PORT: {config.SMTP_PORT}")
        print(f"SMTP_USE_TLS: {config.SMTP_USE_TLS}")
        print(f"SMTP_USERNAME: {config.SMTP_USERNAME}")
        print(f"SMTP_PASSWORD: {'*' * len(config.SMTP_PASSWORD) if config.SMTP_PASSWORD else 'Não configurado'}")
        print(f"EMAIL_FROM: {config.EMAIL_FROM}")
        print(f"EMAIL_TO: {config.EMAIL_TO}")
        print(f"EMAIL_SUBJECT_PREFIX: {config.EMAIL_SUBJECT_PREFIX}")
        print(f"EMAIL_COOLDOWN: {config.EMAIL_COOLDOWN} segundos")
        print(f"SEND_ON_CRITICAL: {config.SEND_ON_CRITICAL}")
        print(f"SEND_ON_WARNING: {config.SEND_ON_WARNING}")
        print(f"SEND_ON_SUCCESS: {config.SEND_ON_SUCCESS}")
        
    except Exception as e:
        print(f"❌ Erro ao mostrar configurações: {e}")

def teste_rapido():
    """Executa um teste rápido das configurações"""
    print("⚡ TESTE RÁPIDO")
    print("-" * 20)
    
    try:
        from email_config import verificar_configuracoes
        return verificar_configuracoes()
    except Exception as e:
        print(f"❌ Erro no teste rápido: {e}")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
