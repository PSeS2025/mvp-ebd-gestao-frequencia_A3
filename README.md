# mvp-ebd-gestao-frequencia_A3
# MVP EBD — Gestão de Frequência e Acompanhamento Pastoral

Sistema web progressivo (**PWA Offline-First**) desenvolvido para otimizar o registro de frequência da Escola Bíblica Dominical (EBD) e automatizar alertas preventivos de evasão (gatilho de 3 faltas consecutivas), promovendo eficiência institucional (**ODS 16 — Meta 16.6**) e inclusão digital (**RT-A01**).

## 🎯 Objetivos do MVP
- **Agilidade na Chamada:** Substituir listas manuais por registro digital em lote com cadastro rápido de visitantes (RF-01 e RF-02).
- **Resiliência Offline:** Garantir operação contínua sem internet via Service Workers e IndexedDB, com sincronização posterior (RNF03).
- **Cuidado Pastoral:** Identificar automaticamente membros com 3 faltas seguidas e registrar o retorno do acolhimento (RF-03 e RF-04).
- **Segurança e Privacidade:** Minimização de dados conforme a LGPD, controle de acesso por perfil (RBAC) e sanitização de entradas (RNF02).

## 🛠️ Tecnologias Utilizadas
- **Back-end:** Python 3.12, FastAPI, SQLAlchemy (SQLite em modo WAL), Pydantic.
- **Front-end (PWA):** HTML5, CSS3 (Contraste ≥ 4.5:1 e alvos táteis ≥ 44x44px), JavaScript Vanilla, IndexedDB, Service Workers.

## 🚀 Como Executar Localmente
1. Clone o repositório:
   ```bash
   git clone [https://github.com/SEU-USUARIO/mvp-ebd-gestao-frequencia_A3.git](https://github.com/SEU-USUARIO/mvp-ebd-gestao-frequencia.git)