**Visao geral (apenas v2 e sem celular)**
- O sistema e um painel web para operar a plataforma 360, gerenciar eventos, iniciar gravacoes com GoPro, configurar parametros, atualizar o software e executar rotinas do equipamento.
- O menu principal fica em [html/www/html/index.php](html/www/html/index.php) e direciona para a versao v2, com acesso a Start GoPro, Eventos, Configuracoes, Wifi, Atualizacoes, Desligar e Reiniciar.

**Como acessar**
- Acesso local: http://192.168.36.36 (ajuste o IP conforme o valor em [html/www/html/360Linux/config.json](html/www/html/360Linux/config.json)).
- O login fica em [html/www/html/360Linux/360v2/login.php](html/www/html/360Linux/360v2/login.php). A validacao usa usuario e senha gravados em [html/www/html/360Linux/config.json](html/www/html/360Linux/config.json).
- Apos login, o menu direciona para: Start GoPro, Eventos, Configuracoes e Wifi.

**Componentes e responsabilidades**
- **Interface web (PHP + JS):**
	- Menu principal v2: [html/www/html/index.php](html/www/html/index.php).
	- Atualizacoes e fluxo de download/execucao: [html/www/html/atualizar.php](html/www/html/atualizar.php) e [html/www/html/script.php](html/www/html/script.php).
	- Configuracoes gerais: [html/www/html/360Linux/360v2/config.php](html/www/html/360Linux/360v2/config.php).
	- Eventos (criar/editar/listar): [html/www/html/360Linux/360v2/eventos.php](html/www/html/360Linux/360v2/eventos.php).
	- Tela do evento (lista de videos + QRCode): [html/www/html/360Linux/360v2/index.php](html/www/html/360Linux/360v2/index.php).
	- Controle remoto (gravar botao start/stop): [html/www/html/360Linux/360v2/controle.php](html/www/html/360Linux/360v2/controle.php).
	- Seguranca de sessao: [html/www/html/360Linux/360v2/seguranca.php](html/www/html/360Linux/360v2/seguranca.php).

- **API local de comandos via HTTP (Node/Express):**
	- Servidor em porta 2323 que executa scripts .sh por GET: [html/www/html/2323/comandos.js](html/www/html/2323/comandos.js) e [html/www/html/360Linux/2323/comandos.js](html/www/html/360Linux/2323/comandos.js).
	- Scripts executados ficam em /var/www/html/2323/*.sh (ex.: reinicios e manutencoes).

- **Automacoes e shell scripts:**
	- Atualizacoes usam scripts como [html/www/html/up.sh](html/www/html/up.sh) e [html/www/html/upNew.php](html/www/html/upNew.php).
	- Existem scripts de rede, reset e manutencao em [html/www/html/360Linux](html/www/html/360Linux).


- **Integracao GoPro:**
	- Comandos HTTP para a GoPro em [html/www/html/360Linux/360v2/goproScript.php](html/www/html/360Linux/360v2/goproScript.php) (controla qualidade, FPS, start/stop, presets e status).
	- Integracao com Python (GoPy) para conexao e controle: [html/www/html/GoPy](html/www/html/GoPy).


- **Dados e configuracoes:**
	- Configuracoes gerais da plataforma em [html/www/html/360Linux/config.json](html/www/html/360Linux/config.json).
	- Configuracao de evento atual e status GoPro em [html/www/html/360Linux/360v2/config.json](html/www/html/360Linux/360v2/config.json).
	- Eventos ficam em [html/www/html/360Linux/360v2/config/eventos/evento.json](html/www/html/360Linux/360v2/config/eventos/evento.json).
	- Progresso de atualizacao em [html/www/html/pc.json](html/www/html/pc.json).

**Fluxos principais**
- **Inicializacao e controle:** Acessa o menu v2 e abre o Start GoPro quando disponivel. A gravacao e o status sao controlados pela API GoPro em [html/www/html/360Linux/360v2/goproScript.php](html/www/html/360Linux/360v2/goproScript.php).
- **Eventos:** [html/www/html/360Linux/360v2/eventos.php](html/www/html/360Linux/360v2/eventos.php) cria/edita eventos e seus parametros (duracao, velocidades, efeitos, audio, frame). O evento selecionado e usado como pasta para videos e exibicao com QRCode em [html/www/html/360Linux/360v2/index.php](html/www/html/360Linux/360v2/index.php).
- **Exibicao retrato:** Tela dedicada para exibicao em formato retrato com loop dos videos do evento e status visivel de carregamento.
- **Atualizacao do sistema:** [html/www/html/atualizar.php](html/www/html/atualizar.php) consulta versao no servidor remoto, dispara download e execucao via [html/www/html/script.php](html/www/html/script.php), e acompanha progresso com [html/www/html/pc.json](html/www/html/pc.json).
- **Comandos de manutencao:** Scripts em /var/www/html/2323 podem ser chamados via HTTP (porta 2323) e sao usados em [html/www/html/programar.php](html/www/html/programar.php).

**Tecnologias usadas**
- Backend: PHP (exec, file_get_contents, JSON).
- Frontend: HTML/CSS + jQuery.
- Automacao: Bash scripts (reset, update, rede, manutencao).
- Servico local: Node.js + Express (porta 2323).
- GoPro: HTTP API local em 10.5.5.9:8080 e scripts PHP.
- Python: GoPy (wrapper para scan/conexao/control).
- Ferramentas Linux: `jq`, `sensors`, `curl`, `wget`, `dos2unix`, `pm2`.

**O que pode ser melhorado**
- **Seguranca:**
	- Proteger endpoints sensiveis (ex.: atualizacao, reiniciar, desligar, execucao de scripts) com autenticacao e verificacao de permissao.
	- Evitar operacoes criticas via GET; usar POST com CSRF token.
	- Validar e sanitizar entradas antes de montar comandos de shell para evitar injeção.
	- Substituir MD5 por hash forte (ex.: bcrypt/Argon2).
	- Reduzir permissoes `chmod 777` e limitar sudo com regras especificas no sudoers.

- **Confiabilidade:**
	- Checar retorno de comandos e exibir mensagens claras para falhas.
	- Centralizar logs (arquivo ou syslog) para atualizacao, GoPro e uploads.
	- Evitar dependencias de arquivos globais e `sleep` no fluxo de update.

- **Manutenibilidade:**
	- Consolidar configuracoes em um unico arquivo e documentar chaves.
	- Extrair constantes (IP, paths) e reduzir valores hardcoded.
	- Separar camadas (UI, API, scripts) e criar endpoints claros.

- **Performance e UX:**
	- Evitar polling intenso (ex.: a cada 3s) quando nao necessario.
	- Melhorar feedback de progresso e estados (ex.: status do upload/render).

- **Seguranca de rede:**
	- Evitar forcar HTTP puro em [html/www/html/360Linux/360v2/index.php](html/www/html/360Linux/360v2/index.php) se houver suporte a TLS.

**Notas finais**
- A versao atual do sistema e mostrada no menu principal e mantida em [html/www/html/360Linux/config.json](html/www/html/360Linux/config.json).
- Os scripts de reset e backup movem a pasta 360Linux para uma pasta de lixo e restauram a partir de backup (ver [html/www/html/script.php](html/www/html/script.php)).

**Documento de arquitetura proposta (v2, GoPro, alta performance)**
- **Objetivo do projeto:** Entregar um sistema web rapido, robusto e simples para operadores de plataforma 360, com foco em configuracao e gravacao via GoPro (multimodelo suportado) e manutencao facil.

**Escopo funcional (MVP e evolucao)**
- **MVP (entrega rapida):**
	- Painel administrativo unificado (config gerais, rede, GoPro, eventos, atualizacoes).
	- Wizard de conexao GoPro (scan -> selecionar -> salvar -> testar -> finalizar).
	- Start/Stop de gravacao GoPro e status em tempo real.
	- Eventos (criar/editar/selecionar) com parametros basicos.
	- Logs centralizados (conexao, erros, atualizacoes, GoPro).

- **Evolucao (fase 2):**
	- Suporte a multiplos perfis por evento (fps/qualidade/preset).
	- Autodiagnostico (rede, armazenamento, temperatura).
	- Exportacao automatica e integracoes externas.

**Arquitetura recomendada**
- **Camada UI:** Frontend estatico (HTML/CSS/JS) com telas: Dashboard, GoPro, Eventos, Configuracoes, Atualizacoes, Logs.
- **API local:** Servico unico (FastAPI ou Node/Fastify) com endpoints REST e rotinas assincronas.
- **Daemon de hardware:** Processo dedicado para comandos de GoPro e scripts (systemd service), evitando chamadas diretas ao shell pela UI.
- **Storage:** JSON ou SQLite (para eventos, logs e configuracoes) com cache em memoria.

**Contrato de API (exemplos)**
- `GET /api/status` -> status geral (storage, rede, GoPro, versao).
- `POST /api/gopro/scan` -> lista dispositivos encontrados.
- `POST /api/gopro/connect` -> conecta e valida.
- `GET /api/gopro/status` -> status, modelo, firmware, bateria.
- `POST /api/gopro/record/start` e `POST /api/gopro/record/stop`.
- `GET /api/events` / `POST /api/events` / `PUT /api/events/:id`.
- `POST /api/update/run` -> atualizacao controlada.

**Painel administrativo (telas obrigatorias)**
- **Dashboard:** status geral, alertas, estado GoPro, storage.
- **GoPro:** wizard de conexao, status ao vivo, configuracao de qualidade/FPS/preset.
- **Eventos:** CRUD e selecao do evento atual.
- **Sistema:** versao, update, reboot, logs.
- **Rede:** wifi (scan, conectar, teste internet).

**Compatibilidade com GoPro (multimodelo)**
- Criar uma camada de adaptacao por modelo (capabilities):
	- `capabilities.json` por modelo com resolucoes, fps, comandos e presets suportados.
	- Fallback automatico quando o modelo nao suporta um recurso.
- Detectar modelo/firmware via endpoint GoPro e carregar o perfil correto.
- Manter um mapeamento de comandos por versao (ex.: modelos 11/12+).

**Performance e estabilidade**
- Evitar polling constante; usar SSE ou WebSocket para status.
- Cache de configuracoes e eventos em memoria.
- Processos longos (update, conversao) devem rodar em fila com status.
- Logs estruturados e rotacao automatica.

**Seguranca e operacao**
- Autenticacao no painel (hash forte, sessao com expiracao).
- Endpoints criticos apenas via POST com CSRF.
- Permissoes minimas no sistema (sem `chmod 777`).
- Backups automáticos de configuracoes/eventos.

**Plano de migracao (sugestao)**
- Fase 1: criar API unica e painel GoPro sem alterar a UI principal.
- Fase 2: mover atualizacoes, eventos e logs para a nova API.
- Fase 3: desativar scripts antigos e consolidar configuracoes.

**Distribuicao e instalacao (Linux e Windows)**
- **Objetivo:** instalador simples com atualizacoes seguras.
- **Linux:** gerar `.deb` e AppImage, registrar servicos `systemd`, e usar atualizador OTA com rollback.
- **Windows:** gerar `.exe` com instalador (MSI/NSIS/Inno Setup), registrar servico do backend e auto-update.
- **Atualizacao:** pacote assinado, checksum, backup automatico e rollback em falha.
