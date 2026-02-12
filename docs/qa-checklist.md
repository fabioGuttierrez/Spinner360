**Checklist de QA (pre-release)**

**Fluxos criticos**
- [ ] Login e sessao persistem corretamente.
- [ ] Dashboard mostra status geral atualizado.
- [ ] Conexao GoPro: scan -> conectar -> validar.
- [ ] Start/Stop de gravacao funciona e reflete status.
- [ ] Upload de video exibe progresso.
- [ ] Processamento/edicao exibe status.
- [ ] Falhas exibem mensagem clara e acao recomendada.

**Eventos**
- [ ] Criar/editar/excluir evento.
- [ ] Selecionar evento atual.
- [ ] Persistencia no storage.

**Confiabilidade**
- [ ] Desconectar GoPro -> UI avisa.
- [ ] Reconnect funciona sem reiniciar sistema.
- [ ] Logs registram erros com metadata.

**Atualizacao**
- [ ] Update valida checksum.
- [ ] Rollback executa em falha.
- [ ] Versao exibida corretamente.

**Seguranca**
- [ ] Endpoints criticos usam POST.
- [ ] CSRF ativo onde aplicavel.
- [ ] Sem permissao 777.

**Performance**
- [ ] Status via SSE/WebSocket (sem polling excessivo).
- [ ] UI responsiva em desktop e mobile.
