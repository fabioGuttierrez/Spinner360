**Guia de agentes (single source of truth)**
- Este documento define como todos os agentes devem atuar no projeto.
- Qualquer alteracao de arquitetura ou padrao deve ser registrada aqui.

**Objetivo do sistema**
- Sistema web embarcado para plataformas 360.
- Foco em confiabilidade comercial, GoPro multimodelo e operacao simples.

**Arquitetura oficial**
- Camada 1: UI estatica (HTML/CSS/JS). Sem execucao de sistema.
- Camada 2: API central (FastAPI ou Node/Fastify). Toda regra de negocio.
- Camada 3: Daemon de hardware (systemd service). Controle GoPro e comandos seguros.
- Camada 4: Storage (SQLite). JSON apenas para capabilities por modelo.

**Stack recomendada**
- Backend: FastAPI ou Node/Fastify.
- UI: HTML/JS simples (React opcional).
- Hardware: service local com comunicacao interna (socket/IPC/Redis).
- Logs: JSON estruturado com rotacao.

**Regras obrigatorias**
- Nenhuma execucao de shell via GET.
- Endpoints criticos apenas via POST + CSRF.
- Sem `chmod 777`.
- Configuracao persistente em SQLite.
- UI nao conhece paths do SO nem comandos.
- Aplicar boas praticas (validacao de entrada, erros previsiveis, logs estruturados).
- Comentarios apenas quando o codigo nao for autoexplicativo, sem redundancia.

**Compatibilidade GoPro**
- Implementar `GoProAdapter` com metodos padronizados.
- Um adapter por familia de modelo (ex.: Hero11, Hero12, Fallback).
- Capabilities por modelo em JSON.
- Fallback automatico quando recurso nao suportado.

**Contrato de API minimo**
- `GET /api/status`
- `POST /api/auth/login`
- `GET /api/gopro/status`
- `POST /api/gopro/scan`
- `POST /api/gopro/connect`
- `POST /api/gopro/record/start`
- `POST /api/gopro/record/stop`
- `GET /api/events`
- `POST /api/events`
- `PUT /api/events/{id}`
- `DELETE /api/events/{id}`
- `POST /api/update/run`
- `GET /api/logs`

**Update e rollback**
- Baixar pacote para /tmp/update_x.
- Validar checksum/assinatura.
- Parar servico.
- Backup da versao anterior.
- Aplicar update.
- Reiniciar servico.
- Se falhar, rollback automatico.

**Observabilidade**
- Logs com campos: timestamp, level, service, message, metadata.
- Painel deve exibir status e erros recentes.

**Experiencia do usuario (status em tempo real)**
- O usuario nunca pode ficar sem feedback visual.
- O painel deve indicar claramente: conexao GoPro, upload, processamento/edicao, sucesso e falha.
- Status deve ser atual em tempo real (SSE/WebSocket) e com mensagens acionaveis.
- Qualquer falha deve sugerir acao (reconectar, repetir envio, abrir logs).
- Deve existir uma tela de exibicao em modo retrato para loop de videos do evento.

**Tela de exibicao (modo retrato)**
- Layout vertical (9:16) com foco total no video.
- Autoplay, loop continuo e troca automatica de videos.
- Indicador visivel de carregamento e estado (carregando, pronto, erro).
- Controles simples: play/pause e proximo/anterior.
- Fallback quando nao houver videos (mensagem clara).
- Botao opcional para sair/retornar ao painel.

**Processo de mudanca**
- Toda nova decisao deve atualizar este arquivo.
- Mudancas que quebram compatibilidade devem ter plano de migracao.

**Roadmap padrao (fases)**
- Fase 1: API central + painel GoPro (wizard, status, start/stop).
- Fase 2: migracao de eventos, logs e atualizacoes para a API.
- Fase 3: daemon de hardware e desativacao do legado.

**Padrao de pastas (referencia)**
- `/app/api` rotas e controladores.
- `/app/core` regras de negocio.
- `/app/hardware` adaptadores e drivers.
- `/app/models` schemas e entidades.
- `/app/services` integracoes externas.
- `/app/logs` arquivos de log.
- `/systemd` unit files.

**Convencoes de naming**
- API: kebab-case nas rotas, substantivos no plural.
- Variaveis: snake_case em Python, camelCase em JS.
- Classes: PascalCase.
- Arquivos: snake_case.

**Checklist antes de entregar**
- API documentada e testada.
- UI nao depende de comandos do SO.
- Daemon de hardware isolado.
- Update com rollback ativo.
- Logs exportaveis.
- Validacao de entrada e erros padronizados.
- Comentarios apenas onde ajudam a leitura.
- Feedback visual para todos os estados criticos (GoPro, upload, processamento, falha).
- Tela de exibicao em retrato validada.
