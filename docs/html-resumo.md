**Resumo do diretorio html (inventario funcional)**
- Objetivo: consolidar telas, configuracoes, APIs e rotinas do sistema atual para consulta sem depender do diretorio html.

**Entradas principais (telas)**
- Menu principal: [html/www/html/index.php](html/www/html/index.php)
- Atualizacoes: [html/www/html/atualizar.php](html/www/html/atualizar.php)
- Programar (suporte): [html/www/html/programar.php](html/www/html/programar.php)
- V2 Login: [html/www/html/360Linux/360v2/login.php](html/www/html/360Linux/360v2/login.php)
- V2 Eventos: [html/www/html/360Linux/360v2/eventos.php](html/www/html/360Linux/360v2/eventos.php)
- V2 Evento (lista de videos): [html/www/html/360Linux/360v2/index.php](html/www/html/360Linux/360v2/index.php)
- V2 Configuracoes: [html/www/html/360Linux/360v2/config.php](html/www/html/360Linux/360v2/config.php)
- V2 Controle remoto: [html/www/html/360Linux/360v2/controle.php](html/www/html/360Linux/360v2/controle.php)
- V2 Start celular: [html/www/html/360Linux/360v2/startCell.php](html/www/html/360Linux/360v2/startCell.php)
- V2 Start GoPro: [html/www/html/360Linux/360v2/startGoPro.php](html/www/html/360Linux/360v2/startGoPro.php)
- V2 Wifi: [html/www/html/360Linux/360v2/wifi.php](html/www/html/360Linux/360v2/wifi.php)
- V2 Espaco: [html/www/html/360Linux/360v2/space.php](html/www/html/360Linux/360v2/space.php)

**Arquivos de configuracao**
- Config geral da plataforma: [html/www/html/360Linux/config.json](html/www/html/360Linux/config.json)
- Estado v2 (evento atual e GoPro): [html/www/html/360Linux/360v2/config.json](html/www/html/360Linux/360v2/config.json)
- Eventos: [html/www/html/360Linux/360v2/config/eventos/evento.json](html/www/html/360Linux/360v2/config/eventos/evento.json)
- Progresso de update: [html/www/html/pc.json](html/www/html/pc.json)

**APIs locais (PHP)**
- Acoes administrativas e update: [html/www/html/script.php](html/www/html/script.php)
- API principal v2 (acoes e estados): [html/www/html/360Linux/360v2/script.php](html/www/html/360Linux/360v2/script.php)
- API Wi-Fi/GoPro (POST): [html/www/html/360Linux/360v2/scriptPost.php](html/www/html/360Linux/360v2/scriptPost.php)
- API GoPro: [html/www/html/360Linux/360v2/goproScript.php](html/www/html/360Linux/360v2/goproScript.php)

**Rotas e acoes relevantes (resumo de comportamento)**
- `script.php`:
	- Atualizacao do sistema (download + execucao de shell).
	- Reset total (swap de pastas 360Linux/backup).
	- Controle de energia (desligar/reiniciar).
	- Atualiza versao em config.json.
- `360v2/script.php`:
	- Alterna modo v2.
	- Controle do estado Start Cell (startCell.json).
	- Contagem de videos e monitoramento de eventos.
	- Registro de status e comandos auxiliares.
- `360v2/goproScript.php`:
	- Ajuste de qualidade/FPS/preset.
	- Start/Stop de gravacao.
	- Status e keep-alive.
	- Rotinas de lista e transferencia.

**Servicos locais (Node)**
- Servidor de comandos em porta 2323: [html/www/html/2323/comandos.js](html/www/html/2323/comandos.js)
- Servidor de comandos (espelho): [html/www/html/360Linux/2323/comandos.js](html/www/html/360Linux/2323/comandos.js)

**Portas e enderecos usados**
- App local: 192.168.36.36 (HTTP).
- GoPro: 10.5.5.9:8080 (HTTP API).
- Node comandos: 2323.

**Rotinas e scripts**
- Update shell: [html/www/html/up.sh](html/www/html/up.sh)
- Update PHP: [html/www/html/upNew.php](html/www/html/upNew.php)
- Scripts de reset e manutencao: [html/www/html/360Linux](html/www/html/360Linux)

**Integracao GoPro**
- Controle por HTTP local (10.5.5.9:8080) via [html/www/html/360Linux/360v2/goproScript.php](html/www/html/360Linux/360v2/goproScript.php)
- Rotinas Python (GoPy): [html/www/html/GoPy](html/www/html/GoPy)

**Dependencias de sistema (observadas)**
- `pm2` para iniciar/parar servicos.
- `jq` para editar JSON.
- `wget`, `curl`, `dos2unix` para update.
- `sensors` para temperatura.

**Fluxos principais (resumo)**
- Login -> menu -> Start GoPro/Eventos/Config/Wifi.
- Start GoPro -> comandos via `goproScript.php`.
- Eventos -> lista videos e exibe QRCode.
- Atualizacao -> download de script + execucao via shell.

**Observacoes relevantes**
- O menu principal alterna v1/v2 pelo campo `v2` em [html/www/html/360Linux/config.json](html/www/html/360Linux/config.json).
- O update baixa scripts remotos e executa via shell.
- Existem arquivos e fluxos legados (v1 e celular) que estao sendo despriorizados.
- A seguranca e feita por sessao simples em [html/www/html/360Linux/360v2/seguranca.php](html/www/html/360Linux/360v2/seguranca.php).

**Sugestoes adicionais**
- Exportar este resumo para PDF e anexar ao manual do operador.
- Criar um inventario de dependencias em [docs/guia-agentes.md](docs/guia-agentes.md) para manter atual.
- Mapear pontos criticos (update, reset, GoPro) com riscos e mitigacoes.
- Registrar o fluxo de exibicao retrato e seus requisitos (feedback de status).
- Criar um mapa de riscos por fluxo (GoPro, update, reset).
- Manter um changelog tecnico separado para suporte.
- Definir uma matriz de compatibilidade GoPro por modelo/firmware.
