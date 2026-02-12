**Mapa de riscos (fluxos criticos)**

**GoPro (conexao e gravacao)**
- **Risco:** desconexao durante gravacao.
- **Impacto:** perda de video e falha no evento.
- **Mitigacao:** monitoramento em tempo real, retry automatico, alerta visual e log.

- **Risco:** comandos incompatíveis por modelo/firmware.
- **Impacto:** start/stop falha.
- **Mitigacao:** adapter por modelo + capabilities + fallback.

**Upload/Processamento**
- **Risco:** upload incompleto.
- **Impacto:** video ausente na exibicao.
- **Mitigacao:** checksum, retry e status claro no painel.

- **Risco:** processamento travado.
- **Impacto:** atraso na entrega.
- **Mitigacao:** timeout, fila monitorada e retomada automatica.

**Atualizacao**
- **Risco:** update corrompido.
- **Impacto:** sistema indisponivel.
- **Mitigacao:** checksum/assinatura + rollback.

- **Risco:** update interrompido.
- **Impacto:** estado inconsistente.
- **Mitigacao:** transacao com backup e health-check.

**Reset/Manutencao**
- **Risco:** perda de dados.
- **Impacto:** eventos nao recuperados.
- **Mitigacao:** backup automatico e confirmacao dupla.
