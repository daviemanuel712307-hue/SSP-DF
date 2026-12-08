
import discord
from discord.ext import commands
from discord import app_commands

GUILD_ID = 1573410060586065950  # SERVIDOR SSPDF - MARCADO
TOKEN = "" 

intents = discord.Intents.default()
intents.members = True
intents.message_content = True
intents.voice_states = True
bot = commands.Bot(command_prefix="!", intents=intents)

DB_FILE = "sspdf_db.json"
def load_db():
    try:
        if os.path.exists(DB_FILE): return json.load(open(DB_FILE, encoding="utf-8"))
    except: pass
    return {"users": {}, "pontos": [], "ponto_aberto": {}, "tickets": [], "corregedoria": [], "funcional": [], "nomeacoes": [], "inqueritos": [], "taloes": [], "boletins": [], "sugestoes": [], "mural": [], "ocorrencias": [], "avisos": []}
def save_db():
    try: json.dump(DB, open(DB_FILE, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    except: pass
DB = load_db()
def user_data(uid):
    uid=str(uid)
    if uid not in DB["users"]: DB["users"][uid]={"xp":0,"pontos_horas":0,"ocorrencias":0,"cargo":"Recruta","patente":"Recruta"}
    return DB["users"][uid]
def E(t,d,cor=0x0B2A4A): return discord.Embed(title=t, description=d, color=cor, timestamp=datetime.datetime.now())
def is_admin(i): return i.user.guild_permissions.administrator or i.user.guild_permissions.manage_guild
def is_mod(i): return i.user.guild_permissions.manage_messages or is_admin(i)
def proto(prefix, lista): return f"{prefix}-{len(lista)+1:04d}"
def find_channel(guild, nome_parte):
    for ch in guild.text_channels:
        if nome_parte.lower() in ch.name.lower(): return ch
    return None
async def log_em(i, nome_parte, embed):
    ch=find_channel(i.guild, nome_parte)
    if ch:
        try: await ch.send(embed=embed)
        except: pass

# ================= MODAIS =================
class FuncionalModal(discord.ui.Modal, title="📄 Solicitar Funcional"):
    nome = discord.ui.TextInput(label="Nome completo (RP)", max_length=80)
    id_rp = discord.ui.TextInput(label="ID / RG (RP)", max_length=20)
    cargo_desejado = discord.ui.TextInput(label="Cargo desejado", placeholder="Ex: Soldado PMDF / Agente PCDF", max_length=50)
    motivo = discord.ui.TextInput(label="Motivo / Experiência", style=discord.TextStyle.paragraph, max_length=500)
    async def on_submit(self, i: discord.Interaction):
        pid=proto("FUNC", DB["funcional"])
        DB["funcional"].append({"id":pid,"nome":str(self.nome),"id_rp":str(self.id_rp),"cargo":str(self.cargo_desejado),"motivo":str(self.motivo),"por":i.user.id,"por_nome":i.user.display_name,"status":"em-analise","data":datetime.datetime.now().strftime("%d/%m %H:%M")}); save_db()
        await i.response.send_message(embed=E("📄 Funcional Solicitada!", f"Protocolo: **{pid}**\nNome: {self.nome}\nCargo: {self.cargo_desejado}\nStatus: Em Análise\n\nA equipe vai analisar em #análise-de-funcional!"), ephemeral=True)
        await log_em(i, "análise-de-funcional", E(f"📄 Nova Solicitação de Funcional - {pid}", f"De: {i.user.mention} ({i.user.display_name})\nNome RP: {self.nome}\nID/RG: {self.id_rp}\nCargo: {self.cargo_desejado}\nMotivo: {self.motivo}\n\nAnalise com os botões abaixo!", cor=0x143D66))
        # manda view de análise no canal de análise - precisa enviar view separada
        ch=find_channel(i.guild, "análise-de-funcional")
        if ch: await ch.send(view=AnaliseFuncionalView(pid))

class CorregedoriaModal(discord.ui.Modal, title="🚨 Atendimento Corregedoria"):
    denunciado = discord.ui.TextInput(label="Quem está sendo denunciado?", max_length=80)
    motivo = discord.ui.TextInput(label="O que aconteceu?", style=discord.TextStyle.paragraph, max_length=600)
    provas = discord.ui.TextInput(label="Provas (link / descrição)", required=False, max_length=200)
    async def on_submit(self, i: discord.Interaction):
        await criar_ticket_corregedoria(i, str(self.denunciado), str(self.motivo), str(self.provas))

class NomeacaoModal(discord.ui.Modal, title="📜 Nomeação e Posse"):
    nome = discord.ui.TextInput(label="Nome do policial", max_length=80)
    cargo = discord.ui.TextInput(label="Novo cargo / patente", placeholder="Ex: Cabo PMDF / Agente PCDF", max_length=50)
    motivo = discord.ui.TextInput(label="Motivo da nomeação", style=discord.TextStyle.paragraph, max_length=300)
    async def on_submit(self, i: discord.Interaction):
        nid=proto("NOME", DB["nomeacoes"])
        DB["nomeacoes"].append({"id":nid,"nome":str(self.nome),"cargo":str(self.cargo),"motivo":str(self.motivo),"por":i.user.display_name,"data":datetime.datetime.now().strftime("%d/%m %H:%M")}); save_db()
        await i.response.send_message(embed=E("📜 Nomeação Registrada!", f"Protocolo: **{nid}**\nPolicial: {self.nome}\nNovo Cargo: {self.cargo}\nPor: {i.user.mention}"), ephemeral=True)
        await log_em(i, "nomeação-e-posse", E(f"📜 Nomeação - {nid}", f"Policial: **{self.nome}**\nNovo Cargo: **{self.cargo}**\nMotivo: {self.motivo}\nPor: {i.user.mention}"))

class InqueritoModal(discord.ui.Modal, title="📂 Abrir Inquérito Policial"):
    titulo = discord.ui.TextInput(label="Título do inquérito", max_length=80)
    envolvidos = discord.ui.TextInput(label="Envolvidos", max_length=150)
    descricao = discord.ui.TextInput(label="Descrição do caso", style=discord.TextStyle.paragraph, max_length=500)
    async def on_submit(self, i: discord.Interaction):
        iid=proto("INQ", DB["inqueritos"])
        DB["inqueritos"].append({"id":iid,"titulo":str(self.titulo),"envolvidos":str(self.envolvidos),"descricao":str(self.descricao),"por":i.user.display_name,"status":"aberto","data":datetime.datetime.now().strftime("%d/%m %H:%M")}); save_db()
        await i.response.send_message(embed=E("📂 Inquérito Aberto!", f"Protocolo: **{iid}**\nTítulo: {self.titulo}\nStatus: Aberto"), ephemeral=True)
        await log_em(i, "inquéritos-policiais", E(f"📂 Inquérito {iid} - {self.titulo}", f"Envolvidos: {self.envolvidos}\nDescrição: {self.descricao}\nAberto por: {i.user.mention}"))

class TalaoModal(discord.ui.Modal, title="🧾 Registro de Talão"):
    numero = discord.ui.TextInput(label="Número do talão", max_length=20)
    tipo = discord.ui.TextInput(label="Tipo", placeholder="Ex: Multa / Advertência / Ocorrência", max_length=50)
    cidadao = discord.ui.TextInput(label="Cidadão", max_length=80)
    descricao = discord.ui.TextInput(label="Descrição", style=discord.TextStyle.paragraph, required=False, max_length=300)
    async def on_submit(self, i: discord.Interaction):
        DB["taloes"].append({"numero":str(self.numero),"tipo":str(self.tipo),"cidadao":str(self.cidadao),"descricao":str(self.descricao),"por":i.user.display_name,"data":datetime.datetime.now().strftime("%d/%m %H:%M")}); save_db()
        await i.response.send_message(embed=E("🧾 Talão Registrado!", f"Talão: **{self.numero}**\nTipo: {self.tipo}\nCidadão: {self.cidadao}\nPor: {i.user.mention}"), ephemeral=True)
        await log_em(i, "registro-de-talões", E(f"🧾 Talão {self.numero}", f"Tipo: {self.tipo}\nCidadão: {self.cidadao}\nDescrição: {self.descricao}\nPor: {i.user.mention}"))

class BoletimModal(discord.ui.Modal, title="📢 Boletim Geral PMDF"):
    titulo = discord.ui.TextInput(label="Título do boletim", max_length=80)
    texto = discord.ui.TextInput(label="Texto do boletim", style=discord.TextStyle.paragraph, max_length=800)
    async def on_submit(self, i: discord.Interaction):
        DB["boletins"].append({"titulo":str(self.titulo),"texto":str(self.texto),"por":i.user.display_name,"data":datetime.datetime.now().strftime("%d/%m %H:%M")}); save_db()
        await i.response.send_message(embed=E("📢 Boletim Publicado!", f"**{self.titulo}**\n\n{self.texto}"), ephemeral=True)
        await log_em(i, "boletim-geral-pmdf", E(f"📢 Boletim - {self.titulo}", f"{self.texto}\n\nPor: {i.user.mention}"))

class SugestaoModal(discord.ui.Modal, title="💡 Sugestão"):
    texto = discord.ui.TextInput(label="Sua sugestão", style=discord.TextStyle.paragraph, max_length=500)
    corporacao = discord.ui.TextInput(label="Para qual corporação?", placeholder="PMDF / PCDF / SSPDF Geral", required=False, max_length=20)
    async def on_submit(self, i: discord.Interaction):
        DB["sugestoes"].append({"texto":str(self.texto),"corp":str(self.corporacao),"por":i.user.display_name}); save_db()
        await i.response.send_message("Sugestão enviada! 💡", ephemeral=True)
        canal = "sugestoes-pmdf" if "PMDF" in str(self.corporacao).upper() else "sugestoes-corporacao" if "PCDF" in str(self.corporacao).upper() else "sugestoes-corporacao"
        await log_em(i, canal, E("💡 Nova Sugestão", f"De: {i.user.mention}\nPara: {self.corporacao}\n\n{self.texto}"))

class OcorrenciaModal(discord.ui.Modal, title="📋 Registrar Ocorrência"):
    cidadao = discord.ui.TextInput(label="Cidadão envolvido", max_length=80)
    crime = discord.ui.TextInput(label="Tipo / Crime", placeholder="Ex: Roubo / Tráfico / Desacato", max_length=80)
    local = discord.ui.TextInput(label="Local", max_length=80)
    descricao = discord.ui.TextInput(label="Descrição", style=discord.TextStyle.paragraph, max_length=500)
    async def on_submit(self, i: discord.Interaction):
        oid=proto("OC", DB["ocorrencias"])
        DB["ocorrencias"].append({"id":oid,"cidadao":str(self.cidadao),"crime":str(self.crime),"local":str(self.local),"descricao":str(self.descricao),"por":i.user.display_name,"data":datetime.datetime.now().strftime("%d/%m %H:%M")}); save_db()
        await i.response.send_message(embed=E("📋 Ocorrência Registrada!", f"Protocolo: **{oid}**\nCidadão: {self.cidadao}\nCrime: {self.crime}\nLocal: {self.local}"), ephemeral=True)
        await log_em(i, "chat-geral-segurança", E(f"📋 Ocorrência {oid}", f"Cidadão: {self.cidadao}\nCrime: {self.crime}\nLocal: {self.local}\nDescrição: {self.descricao}\nPor: {i.user.mention}"))

# ================= CORREGEDORIA =================
async def criar_ticket_corregedoria(i, denunciado, motivo, provas):
    guild=i.guild
    overwrites={guild.default_role: discord.PermissionOverwrite(view_channel=False), i.user: discord.PermissionOverwrite(view_channel=True, send_messages=True), guild.me: discord.PermissionOverwrite(view_channel=True, send_messages=True)}
    for r in guild.roles:
        if r.permissions.administrator or r.permissions.manage_messages: overwrites[r]=discord.PermissionOverwrite(view_channel=True, send_messages=True)
    tid=proto("CORR", DB["corregedoria"])
    try: canal=await guild.create_text_channel(name=f"corregedoria-{tid.lower()}", overwrites=overwrites, reason="Corregedoria")
    except Exception as e: return await i.response.send_message(f"Não consegui criar o canal! Erro: {e}", ephemeral=True)
    DB["corregedoria"].append({"id":tid,"canal":canal.id,"denunciado":denunciado,"motivo":motivo,"provas":provas,"por":i.user.id,"por_nome":i.user.display_name,"status":"aberto","data":datetime.datetime.now().strftime("%d/%m %H:%M")}); save_db()
    await canal.send(content=f"{i.user.mention} - atendimento da Corregedoria criado. Só você e a Corregedoria veem aqui.", embed=E(f"🚨 Corregedoria - {tid}", f"Denunciado: {denunciado}\nMotivo: {motivo}\nProvas: {provas}\nDenunciante: {i.user.mention}\nStatus: Aberto"), view=CorregedoriaAcoesView(tid))
    await i.response.send_message(f"Atendimento da Corregedoria criado! Vai pra {canal.mention} 🚨", ephemeral=True)
    await log_em(i, "logs-ticket-corregedoria", E(f"📋 Log Corregedoria - {tid}", f"Denunciado: {denunciado}\nDenunciante: {i.user.mention}\nStatus: Aberto"))

class CorregedoriaAcoesView(discord.ui.View):
    def __init__(self, tid): super().__init__(timeout=None); self.tid=tid
    def get_t(self):
        for t in DB["corregedoria"]:
            if t["id"]==self.tid: return t
    @discord.ui.button(label="✅ Analisar", style=discord.ButtonStyle.primary)
    async def analisar(self, i: discord.Interaction, b: discord.ui.Button):
        t=self.get_t()
        if t: t["status"]="em-analise"; save_db()
        await i.response.send_message(f"{i.user.mention} está analisando esse caso! 🔍")
        await log_em(i, "análise-de-ticket-corregedoria", E(f"🔍 Análise - {self.tid}", f"Analisado por: {i.user.mention}\nStatus: Em Análise"))
    @discord.ui.button(label="📄 Transcript", style=discord.ButtonStyle.secondary)
    async def transcript(self, i: discord.Interaction, b: discord.ui.Button):
        msgs=[]
        async for m in i.channel.history(limit=100): msgs.append(f"{m.author.display_name}: {m.content}")
        await i.response.send_message(f"Transcript: {len(msgs)} mensagens salvas!", ephemeral=True)
        await i.channel.send(f"```{chr(10).join(reversed(msgs))[:1800]}```")
    @discord.ui.button(label="🔒 Fechar", style=discord.ButtonStyle.danger)
    async def fechar(self, i: discord.Interaction, b: discord.ui.Button):
        t=self.get_t()
        if t: t["status"]="fechado"; save_db()
        await i.response.send_message("Atendimento da Corregedoria fechado! 🔒")
        await log_em(i, "logs-ticket-corregedoria", E(f"🔒 Fechado - {self.tid}", f"Fechado por: {i.user.mention}"))
        try: await i.channel.edit(name=f"fechado-{i.channel.name}")
        except: pass

class AnaliseFuncionalView(discord.ui.View):
    def __init__(self, pid): super().__init__(timeout=None); self.pid=pid
    @discord.ui.button(label="✅ Aprovar", style=discord.ButtonStyle.green)
    async def aprovar(self, i: discord.Interaction, b: discord.ui.Button):
        for f in DB["funcional"]:
            if f["id"]==self.pid: f["status"]="aprovado"; save_db(); await i.response.send_message(f"Funcional **{self.pid}** aprovada por {i.user.mention}! ✅"); return
    @discord.ui.button(label="❌ Reprovar", style=discord.ButtonStyle.danger)
    async def reprovar(self, i: discord.Interaction, b: discord.ui.Button):
        for f in DB["funcional"]:
            if f["id"]==self.pid: f["status"]="reprovado"; save_db(); await i.response.send_message(f"Funcional **{self.pid}** reprovada por {i.user.mention}! ❌"); return
    @discord.ui.button(label="📋 Ver Detalhes", style=discord.ButtonStyle.secondary)
    async def detalhes(self, i: discord.Interaction, b: discord.ui.Button):
        for f in DB["funcional"]:
            if f["id"]==self.pid: await i.response.send_message(embed=E(f"📄 Funcional {self.pid}", f"Nome: {f['nome']}\nID: {f['id_rp']}\nCargo: {f['cargo']}\nMotivo: {f['motivo']}\nStatus: {f['status']}"), ephemeral=True); return

# ================= BATE-PONTO =================
class BatePontoView(discord.ui.View):
    def __init__(self): super().__init__(timeout=None)
    async def atualizar(self, i):
        # Atualiza a mensagem com quem está em serviço
        em_servico=[k for k,v in DB["ponto_aberto"].items() if v.get("status")=="aberto"]
        nomes=[]
        for uid in em_servico:
            try: u=await bot.fetch_user(int(uid)); nomes.append(f"- {u.display_name} - desde {DB['ponto_aberto'][uid].get('abertura','?')}")
            except: nomes.append(f"- {uid}")
        embed=E("⏰ BATE-PONTO SSPDF", f"**Em serviço agora: {len(em_servico)}**\n\n" + ("\n".join(nomes) if nomes else "- Ninguém em serviço ainda"), cor=0x0B2A4A)
        embed.set_footer(text="SSPDF • Brasília DF • Atualiza sozinho")
        try: await i.message.edit(embed=embed, view=self)
        except: pass
    @discord.ui.button(label="🟢 Abrir Ponto", style=discord.ButtonStyle.green)
    async def abrir(self, i: discord.Interaction, b: discord.ui.Button):
        uid=str(i.user.id)
        if uid in DB["ponto_aberto"] and DB["ponto_aberto"][uid].get("status")=="aberto": return await i.response.send_message("Teu ponto já tá aberto!", ephemeral=True)
        agora=datetime.datetime.now().strftime("%d/%m %H:%M")
        DB["ponto_aberto"][uid]={"abertura":agora,"status":"aberto","pausas":[]}; save_db()
        await i.response.send_message(f"Ponto aberto! 🟢 {agora}", ephemeral=True)
        await log_em(i, "registro-de-ponto-abertura", E("🟢 Ponto Aberto", f"Policial: {i.user.mention}\nAbertura: {agora}"))
        await self.atualizar(i)
    @discord.ui.button(label="⏸️ Pausa", style=discord.ButtonStyle.secondary)
    async def pausa(self, i: discord.Interaction, b: discord.ui.Button):
        uid=str(i.user.id)
        if uid not in DB["ponto_aberto"] or DB["ponto_aberto"][uid].get("status")!="aberto": return await i.response.send_message("Abre teu ponto primeiro!", ephemeral=True)
        agora=datetime.datetime.now().strftime("%d/%m %H:%M")
        DB["ponto_aberto"][uid]["status"]="pausa"; DB["ponto_aberto"][uid]["pausas"].append(agora); save_db()
        await i.response.send_message(f"Pausa registrada! ⏸️ {agora}", ephemeral=True)
        await log_em(i, "registro-de-ponto-pausa", E("⏸️ Pausa", f"Policial: {i.user.mention}\nPausa: {agora}"))
        await self.atualizar(i)
    @discord.ui.button(label="▶️ Retomar / Resumo", style=discord.ButtonStyle.primary)
    async def resumo(self, i: discord.Interaction, b: discord.ui.Button):
        uid=str(i.user.id)
        if uid not in DB["ponto_aberto"]: return await i.response.send_message("Tu não tem ponto aberto!", ephemeral=True)
        DB["ponto_aberto"][uid]["status"]="aberto"; save_db()
        await i.response.send_message(embed=E("📋 Resumo do Ponto", f"Policial: {i.user.mention}\nAbertura: {DB['ponto_aberto'][uid].get('abertura')}\nPausas: {len(DB['ponto_aberto'][uid].get('pausas',[]))}\nStatus: Em serviço"), ephemeral=True)
        await log_em(i, "registro-de-ponto-resumo", E("📋 Resumo", f"Policial: {i.user.mention}\nAbertura: {DB['ponto_aberto'][uid].get('abertura')}"))
        await self.atualizar(i)
    @discord.ui.button(label="🔴 Fechar Ponto", style=discord.ButtonStyle.danger)
    async def fechar(self, i: discord.Interaction, b: discord.ui.Button):
        uid=str(i.user.id)
        if uid not in DB["ponto_aberto"]: return await i.response.send_message("Tu não tem ponto aberto!", ephemeral=True)
        agora=datetime.datetime.now().strftime("%d/%m %H:%M")
        abertura=DB["ponto_aberto"][uid].get("abertura","?")
        DB["pontos"].append({"policial":i.user.display_name,"policial_id":i.user.id,"abertura":abertura,"fechamento":agora,"pausas":DB["ponto_aberto"][uid].get("pausas",[])}); del DB["ponto_aberto"][uid]; save_db()
        await i.response.send_message(f"Ponto fechado! 🔴\nAbertura: {abertura}\nFechamento: {agora}", ephemeral=True)
        await log_em(i, "registro-de-ponto-fechamento", E("🔴 Ponto Fechado", f"Policial: {i.user.mention}\nAbertura: {abertura}\nFechamento: {agora}"))
        await self.atualizar(i)

# ================= PAINÉIS POR CATEGORIA =================
class PortariaView(discord.ui.View):
    def __init__(self): super().__init__(timeout=None)
    @discord.ui.button(label="📄 Solicitar Funcional", style=discord.ButtonStyle.primary, row=0)
    async def func(self, i: discord.Interaction, b: discord.ui.Button): await i.response.send_modal(FuncionalModal())
    @discord.ui.button(label="🚨 Corregedoria", style=discord.ButtonStyle.danger, row=0)
    async def corr(self, i: discord.Interaction, b: discord.ui.Button): await i.response.send_modal(CorregedoriaModal())
    @discord.ui.button(label="📜 Nomeação e Posse", style=discord.ButtonStyle.secondary, row=0)
    async def nome(self, i: discord.Interaction, b: discord.ui.Button):
        if not is_mod(i): return await i.response.send_message("Só comando pode nomear!", ephemeral=True)
        await i.response.send_modal(NomeacaoModal())
    @discord.ui.button(label="📢 Avisos Civis", style=discord.ButtonStyle.secondary, row=1)
    async def avisos(self, i: discord.Interaction, b: discord.ui.Button):
        await i.response.send_message(embed=E("📢 Avisos Civis", "Fica de olho no canal #avisos-civis! Qualquer novidade a SSPDF posta lá!"), ephemeral=True)

class CentroView(discord.ui.View):
    def __init__(self): super().__init__(timeout=None)
    @discord.ui.button(label="⏰ Bate-Ponto", style=discord.ButtonStyle.green, row=0)
    async def ponto(self, i: discord.Interaction, b: discord.ui.Button):
        await i.response.send_message(embed=E("⏰ BATE-PONTO SSPDF", "Em serviço agora: 0\n\nClica em Abrir Ponto pra entrar em serviço!"), view=BatePontoView(), ephemeral=True)
    @discord.ui.button(label="📋 Ocorrência", style=discord.ButtonStyle.primary, row=0)
    async def ocorr(self, i: discord.Interaction, b: discord.ui.Button): await i.response.send_modal(OcorrenciaModal())
    @discord.ui.button(label="📢 Avisos Gerais", style=discord.ButtonStyle.secondary, row=0)
    async def avisos(self, i: discord.Interaction, b: discord.ui.Button): await i.response.send_message(embed=E("📢 Avisos Gerais", "Fica de olho em #avisos-gerais!"), ephemeral=True)
    @discord.ui.button(label="🎤 Reunião Geral", style=discord.ButtonStyle.secondary, row=1)
    async def reuniao(self, i: discord.Interaction, b: discord.ui.Button):
        await i.response.send_message(embed=E("🎤 Reunião Geral", "Reunião marcada! Entra no canal #REUNIÃO GERAL na hora marcada!"))
        m=await i.original_response(); await m.add_reaction("✅")
    @discord.ui.button(label="💤 AFK", style=discord.ButtonStyle.grey, row=1)
    async def afk(self, i: discord.Interaction, b: discord.ui.Button): await i.response.send_message(f"{i.user.mention} está AFK! 💤", ephemeral=False)

class PCDFView(discord.ui.View):
    def __init__(self): super().__init__(timeout=None)
    @discord.ui.button(label="📂 Abrir Inquérito", style=discord.ButtonStyle.primary, row=0)
    async def inq(self, i: discord.Interaction, b: discord.ui.Button): await i.response.send_modal(InqueritoModal())
    @discord.ui.button(label="📂 Ver Inquéritos", style=discord.ButtonStyle.secondary, row=0)
    async def ver_inq(self, i: discord.Interaction, b: discord.ui.Button):
        if not DB["inqueritos"]: return await i.response.send_message("Nenhum inquérito ainda!", ephemeral=True)
        txt="\n".join([f"{x['id']} - **{x['titulo']}** - {x['status']} - {x['por']}" for x in DB["inqueritos"][-10:]])
        await i.response.send_message(embed=E("📂 Inquéritos Policiais", txt), ephemeral=True)
    @discord.ui.button(label="💡 Sugestão PCDF", style=discord.ButtonStyle.secondary, row=0)
    async def sug(self, i: discord.Interaction, b: discord.ui.Button): await i.response.send_modal(SugestaoModal())
    @discord.ui.button(label="🏆 Hierarquia PCDF", style=discord.ButtonStyle.secondary, row=1)
    async def hier(self, i: discord.Interaction, b: discord.ui.Button):
        await i.response.send_message(embed=E("🏆 Hierarquia PCDF", "Delegado Geral → Delegado → Investigador Chefe → Investigador → Escrivão → Agente → Recruta\n\nVê o canal #hierarquia-e-cargos pra lista completa!"), ephemeral=True)
    @discord.ui.button(label="📜 Regras PCDF", style=discord.ButtonStyle.secondary, row=1)
    async def regras(self, i: discord.Interaction, b: discord.ui.Button):
        await i.response.send_message(embed=E("📜 Regras e Conduta - PCDF", "1. Respeitar hierarquia\n2. Não vazar informações de inquérito\n3. Usar farda em serviço\n4. Registrar tudo com protocolo\n\nVê #regras-e-conduta completa!"), ephemeral=True)
    @discord.ui.button(label="🖼️ Galeria Operacional", style=discord.ButtonStyle.grey, row=1)
    async def gal(self, i: discord.Interaction, b: discord.ui.Button): await i.response.send_message(embed=E("🖼️ Galeria Operacional", "Manda tua foto de operação aqui em #galeria-operacional!"), ephemeral=True)

class PMDFView(discord.ui.View):
    def __init__(self): super().__init__(timeout=None)
    @discord.ui.button(label="🧾 Registrar Talão", style=discord.ButtonStyle.primary, row=0)
    async def talao(self, i: discord.Interaction, b: discord.ui.Button): await i.response.send_modal(TalaoModal())
    @discord.ui.button(label="📢 Boletim Geral", style=discord.ButtonStyle.danger, row=0)
    async def boletim(self, i: discord.Interaction, b: discord.ui.Button):
        if not is_mod(i): return await i.response.send_message("Só comando pode publicar boletim!", ephemeral=True)
        await i.response.send_modal(BoletimModal())
    @discord.ui.button(label="📋 Ver Talões", style=discord.ButtonStyle.secondary, row=0)
    async def ver_talao(self, i: discord.Interaction, b: discord.ui.Button):
        if not DB["taloes"]: return await i.response.send_message("Nenhum talão ainda!", ephemeral=True)
        txt="\n".join([f"{x['numero']} - {x['tipo']} - {x['cidadao']} - {x['por']}" for x in DB["taloes"][-10:]])
        await i.response.send_message(embed=E("🧾 Registro de Talões", txt), ephemeral=True)
    @discord.ui.button(label="💡 Sugestão PMDF", style=discord.ButtonStyle.secondary, row=1)
    async def sug(self, i: discord.Interaction, b: discord.ui.Button): await i.response.send_modal(SugestaoModal())
    @discord.ui.button(label="🖼️ Mural Operacional", style=discord.ButtonStyle.secondary, row=1)
    async def mural(self, i: discord.Interaction, b: discord.ui.Button):
        txt="\n".join(DB["mural"][-10:]) if DB["mural"] else "Mural vazio!"
        await i.response.send_message(embed=E("🖼️ Mural Operacional", txt), ephemeral=True)
    @discord.ui.button(label="🏆 Hierarquia PMDF", style=discord.ButtonStyle.secondary, row=1)
    async def hier(self, i: discord.Interaction, b: discord.ui.Button):
        await i.response.send_message(embed=E("🏆 Hierarquia PMDF", "Coronel → Tenente-Coronel → Major → Capitão → Tenente → Aspirante → Subtenente → Sargento → Cabo → Soldado → Recruta\n\nVê #hierarquia-e-patentes completa!"), ephemeral=True)
    @discord.ui.button(label="📜 Regulamento", style=discord.ButtonStyle.secondary, row=2)
    async def reg(self, i: discord.Interaction, b: discord.ui.Button):
        await i.response.send_message(embed=E("📜 Regulamento Disciplinar - PMDF", "1. Respeitar hierarquia\n2. Não abandonar patrulha\n3. Usar farda e viatura padrão\n4. Registrar talão e ocorrência\n\nVê #regulamento-disciplinar completo!"), ephemeral=True)

# ================= CENTRAL =================
def central_embed():
    e=E("🏠 CENTRAL SSPDF - BRASÍLIA DF", "POLÍCIA GERAL • SSP-DF • GTA RP\n\nTodos os sistemas em um só lugar!", cor=0x0B2A4A)
    e.add_field(name="🏛️ Portaria Institucional", value="Boas-vindas, Chat Civil, Solicitar Funcional, Avisos Civis, Nomeação, Corregedoria", inline=False)
    e.add_field(name="🛡️ Centro Integrado de Segurança", value="Chat Geral, Avisos Gerais, Bate-Ponto, Reunião Geral, AFK", inline=False)
    e.add_field(name="🔵 PCDF - Polícia Civil", value="Chat PCDF, Galeria, Sugestões, Inquéritos, Avisos, Hierarquia, Regras", inline=False)
    e.add_field(name="🟢 PMDF - Polícia Militar", value="Bate-Papo Tropa, Sugestões, Mural, Boletim, Regulamento, Talões, Hierarquia", inline=False)
    e.set_footer(text="SSPDF • Brasília DF • Tudo salvo, com protocolo e log")
    return e

class CentralView(discord.ui.View):
    def __init__(self): super().__init__(timeout=None)
    @discord.ui.button(label="🏛️ PORTARIA", style=discord.ButtonStyle.primary, row=0)
    async def portaria(self, i: discord.Interaction, b: discord.ui.Button): await i.response.send_message(embed=E("🏛️ Portaria Institucional - SSP-DF", "Solicitar Funcional, Corregedoria, Nomeação, Avisos Civis"), view=PortariaView(), ephemeral=True)
    @discord.ui.button(label="🛡️ CENTRO INTEGRADO", style=discord.ButtonStyle.primary, row=0)
    async def centro(self, i: discord.Interaction, b: discord.ui.Button): await i.response.send_message(embed=E("🛡️ Centro Integrado de Segurança", "Bate-Ponto, Ocorrência, Avisos Gerais, Reunião, AFK"), view=CentroView(), ephemeral=True)
    @discord.ui.button(label="🔵 PCDF", style=discord.ButtonStyle.primary, row=1)
    async def pcdf(self, i: discord.Interaction, b: discord.ui.Button): await i.response.send_message(embed=E("🔵 PCDF - Polícia Civil", "Inquéritos, Sugestões, Hierarquia, Regras, Galeria"), view=PCDFView(), ephemeral=True)
    @discord.ui.button(label="🟢 PMDF", style=discord.ButtonStyle.success, row=1)
    async def pmdf(self, i: discord.Interaction, b: discord.ui.Button): await i.response.send_message(embed=E("🟢 PMDF - Polícia Militar", "Talões, Boletim, Mural, Sugestões, Hierarquia, Regulamento"), view=PMDFView(), ephemeral=True)
    @discord.ui.button(label="⏰ BATE-PONTO", style=discord.ButtonStyle.green, row=2)
    async def ponto(self, i: discord.Interaction, b: discord.ui.Button): await i.response.send_message(embed=E("⏰ BATE-PONTO SSPDF", "Em serviço agora: 0"), view=BatePontoView(), ephemeral=True)

# ================= COMANDOS =================
@bot.event
async def on_ready():
    print(f"BOT LIGADO: {bot.user}")
    if GUILD_ID != 0:
        g=discord.Object(id=GUILD_ID); bot.tree.copy_global_to(guild=g); await bot.tree.sync(guild=g); print("SINCRONIZADO!")
    else: await bot.tree.sync(); print("SINCRONIZADO GLOBAL")
    print("POSTANDO PAINEIS AUTOMATICOS...")
    try:
        await postar_todos_paineis_automaticos_completo() if "postar_todos_paineis_automaticos_completo" in dir() else await postar_todos_paineis_automaticos()
    except Exception as e: print(f"Erro painel auto: {e}")
    print("PAINEIS AUTOMATICOS PRONTOS!")
@bot.event
async def on_member_join(member):
    ch=find_channel(member.guild, "boas-vindas")
    if ch: await ch.send(embed=E("🏛️ Boas-Vindas - SSPDF", f"Bem-vindo(a), {member.mention}!\n\nVocê entrou na **SSPDF - Brasília DF**!\n\n1. Leia #regras-e-conduta e #regulamento-disciplinar\n2. Solicite seu funcional em #solicitar-funcional\n3. Abra seu ponto em #bate-ponto\n\nBom RP! 🚔"))

@bot.tree.command(name="central", description="Abrir central principal SSPDF")
async def central(i: discord.Interaction): await i.response.send_message(embed=central_embed(), view=CentralView())
@bot.tree.command(name="painel-portaria", description="Abrir painel da portaria")
async def painel_portaria(i: discord.Interaction): await i.response.send_message(embed=E("🏛️ Portaria Institucional", "Solicitar Funcional, Corregedoria, Nomeação"), view=PortariaView())
@bot.tree.command(name="painel-centro", description="Abrir painel centro integrado")
async def painel_centro(i: discord.Interaction): await i.response.send_message(embed=E("🛡️ Centro Integrado", "Bate-Ponto, Ocorrência, Avisos"), view=CentroView())
@bot.tree.command(name="painel-pcdf", description="Abrir painel PCDF")
async def painel_pcdf(i: discord.Interaction): await i.response.send_message(embed=E("🔵 PCDF", "Inquéritos, Sugestões, Hierarquia"), view=PCDFView())
@bot.tree.command(name="painel-pmdf", description="Abrir painel PMDF")
async def painel_pmdf(i: discord.Interaction): await i.response.send_message(embed=E("🟢 PMDF", "Talões, Boletim, Mural"), view=PMDFView())
@bot.tree.command(name="painel-bate-ponto", description="Abrir painel bate-ponto")
async def painel_ponto(i: discord.Interaction): await i.response.send_message(embed=E("⏰ BATE-PONTO SSPDF", "Em serviço agora: 0"), view=BatePontoView())
@bot.tree.command(name="solicitar-funcional", description="Solicitar funcional")
async def sol_func(i: discord.Interaction): await i.response.send_modal(FuncionalModal())
@bot.tree.command(name="atendimento-corregedoria", description="Abrir atendimento da corregedoria")
async def atend_corr(i: discord.Interaction): await i.response.send_modal(CorregedoriaModal())
@bot.tree.command(name="nomeacao-e-posse", description="Registrar nomeação")
async def nomeacao(i: discord.Interaction):
    if not is_mod(i): return await i.response.send_message("Só comando!", ephemeral=True)
    await i.response.send_modal(NomeacaoModal())
@bot.tree.command(name="bate-ponto", description="Abrir / fechar ponto")
async def bate_ponto(i: discord.Interaction): await i.response.send_message(embed=E("⏰ BATE-PONTO SSPDF", "Clica nos botões!"), view=BatePontoView())
@bot.tree.command(name="registro-de-ponto-resumo", description="Ver resumo do ponto")
async def resumo_ponto(i: discord.Interaction):
    uid=str(i.user.id)
    if uid in DB["ponto_aberto"]: await i.response.send_message(embed=E("📋 Resumo", f"Abertura: {DB['ponto_aberto'][uid].get('abertura')}\nStatus: {DB['ponto_aberto'][uid].get('status')}"), ephemeral=True)
    else: await i.response.send_message("Tu não tem ponto aberto!", ephemeral=True)
@bot.tree.command(name="inquerito-criar", description="Abrir inquérito policial")
async def inq_criar(i: discord.Interaction): await i.response.send_modal(InqueritoModal())
@bot.tree.command(name="inqueritos-policiais", description="Ver inquéritos")
async def inq_ver(i: discord.Interaction):
    if not DB["inqueritos"]: return await i.response.send_message("Nenhum inquérito!", ephemeral=True)
    await i.response.send_message(embed=E("📂 Inquéritos", "\n".join([f"{x['id']} - {x['titulo']} - {x['status']}" for x in DB["inqueritos"][-10:]])))
@bot.tree.command(name="registro-de-taloes", description="Registrar talão")
async def talao_cmd(i: discord.Interaction): await i.response.send_modal(TalaoModal())
@bot.tree.command(name="boletim-geral-pmdf", description="Publicar boletim")
async def boletim_cmd(i: discord.Interaction):
    if not is_mod(i): return await i.response.send_message("Só comando!", ephemeral=True)
    await i.response.send_modal(BoletimModal())
@bot.tree.command(name="ocorrencia", description="Registrar ocorrência")
async def ocorr_cmd(i: discord.Interaction): await i.response.send_modal(OcorrenciaModal())
@bot.tree.command(name="sugestao", description="Enviar sugestão")
async def sug_cmd(i: discord.Interaction): await i.response.send_modal(SugestaoModal())
@bot.tree.command(name="configurar", description="Configurar todos os paineis (admin)")
async def configurar(i: discord.Interaction):
    if not is_admin(i): return await i.response.send_message("Só admin!", ephemeral=True)
    await i.response.send_message(embed=central_embed(), view=CentralView())
    await i.followup.send("Central publicada! Fixa ela! 📌\n\nAgora usa:\n/painel-portaria em #solicitar-funcional\n/painel-bate-ponto em #bate-ponto\n/painel-pcdf em #chat-pcdf\n/painel-pmdf em #bate-papo-tropa", ephemeral=True)

# ===== ADICAO TOP - SERVIDOR LOTADO =====

# ================= SOLICITAR SET + MAIS COISA - SERVIDOR LOTADO =================
# SET = conjunto completo: farda + colete + arma + rádio + viatura - igual policia real usa
class SetModal(discord.ui.Modal, title="👮 Solicitar SET"):
    tipo_set = discord.ui.TextInput(label="Qual SET?", placeholder="Ex: SET Patrulha / SET Operação / SET Gala / SET Civil", max_length=50)
    tamanho = discord.ui.TextInput(label="Tamanho da farda", placeholder="Ex: M / G / GG", required=False, max_length=10)
    motivo = discord.ui.TextInput(label="Motivo / Para onde vai usar?", style=discord.TextStyle.paragraph, max_length=400)
    async def on_submit(self, i: discord.Interaction):
        sid = proto("SET", DB.setdefault("sets", []))
        DB["sets"].append({"id": sid, "set": str(self.tipo_set), "tamanho": str(self.tamanho), "motivo": str(self.motivo), "por": i.user.display_name, "por_id": i.user.id, "status": "pendente", "data": datetime.datetime.now().strftime("%d/%m %H:%M")}); save_db()
        await i.response.send_message(embed=E("👮 SET Solicitado!", f"Protocolo: **{sid}**\nSET: {self.tipo_set}\nTamanho: {self.tamanho}\nStatus: Pendente - aguardando aprovação do comando!\n\nQuando aprovar, tu recebe teu SET completo!"), ephemeral=True)
        await log_em(i, "chat-geral-segurança", E(f"👮 Novo SET Solicitado - {sid}", f"Policial: {i.user.mention}\nSET: {self.tipo_set}\nTamanho: {self.tamanho}\nMotivo: {self.motivo}\n\nComando, aprova aqui embaixo!"))
        ch = find_channel(i.guild, "chat-geral-segurança")
        if ch: await ch.send(view=SetAprovarView(sid))

class SetAprovarView(discord.ui.View):
    def __init__(self, sid): super().__init__(timeout=None); self.sid = sid
    @discord.ui.button(label="✅ Aprovar SET", style=discord.ButtonStyle.green)
    async def aprovar(self, i: discord.Interaction, b: discord.ui.Button):
        if not is_mod(i): return await i.response.send_message("Só comando pode aprovar SET!", ephemeral=True)
        for s in DB.get("sets", []):
            if s["id"] == self.sid:
                s["status"] = "aprovado"; save_db()
                await i.response.send_message(f"SET **{self.sid}** aprovado por {i.user.mention}! ✅\n<@{s['por_id']}> pode retirar teu SET!")
                return
    @discord.ui.button(label="❌ Negar SET", style=discord.ButtonStyle.danger)
    async def negar(self, i: discord.Interaction, b: discord.ui.Button):
        if not is_mod(i): return await i.response.send_message("Só comando!", ephemeral=True)
        for s in DB.get("sets", []):
            if s["id"] == self.sid: s["status"] = "negado"; save_db(); await i.response.send_message(f"SET **{self.sid}** negado! ❌"); return
    @discord.ui.button(label="📦 Entregue", style=discord.ButtonStyle.secondary)
    async def entregue(self, i: discord.Interaction, b: discord.ui.Button):
        for s in DB.get("sets", []):
            if s["id"] == self.sid: s["status"] = "entregue"; save_db(); await i.response.send_message(f"SET **{self.sid}** marcado como entregue! 📦"); return

class ViaturaModal(discord.ui.Modal, title="🚔 Solicitar Viatura"):
    tipo = discord.ui.TextInput(label="Qual viatura?", placeholder="Ex: Viatura Patrulha / Viatura Operação / Moto / Blindado", max_length=60)
    placa = discord.ui.TextInput(label="Placa desejada (se tiver)", required=False, max_length=20)
    motivo = discord.ui.TextInput(label="Para onde / Por que?", style=discord.TextStyle.paragraph, max_length=300)
    async def on_submit(self, i: discord.Interaction):
        vid = proto("VTR", DB.setdefault("viaturas", []))
        DB["viaturas"].append({"id": vid, "tipo": str(self.tipo), "placa": str(self.placa), "motivo": str(self.motivo), "por": i.user.display_name, "status": "em-uso", "data": datetime.datetime.now().strftime("%d/%m %H:%M")}); save_db()
        await i.response.send_message(embed=E("🚔 Viatura Solicitada!", f"Protocolo: **{vid}**\nViatura: {self.tipo}\nPlaca: {self.placa}\nStatus: Em uso por você!\n\nDevolve quando terminar em /viatura-devolver!"), ephemeral=True)
        await log_em(i, "chat-geral-segurança", E(f"🚔 Viatura - {vid}", f"Policial: {i.user.mention}\nViatura: {self.tipo}\nPlaca: {self.placa}"))

class ArmamentoModal(discord.ui.Modal, title="🔫 Solicitar Armamento"):
    arma = discord.ui.TextInput(label="Qual arma?", placeholder="Ex: Pistola / Fuzil / Escopeta / Taser", max_length=60)
    municao = discord.ui.TextInput(label="Munição", placeholder="Ex: 100 balas", required=False, max_length=30)
    motivo = discord.ui.TextInput(label="Motivo", style=discord.TextStyle.paragraph, max_length=300)
    async def on_submit(self, i: discord.Interaction):
        aid = proto("ARM", DB.setdefault("armamentos", []))
        DB["armamentos"].append({"id": aid, "arma": str(self.arma), "municao": str(self.municao), "motivo": str(self.motivo), "por": i.user.display_name, "status": "retirado", "data": datetime.datetime.now().strftime("%d/%m %H:%M")}); save_db()
        await i.response.send_message(embed=E("🔫 Armamento Solicitado!", f"Protocolo: **{aid}**\nArma: {self.arma}\nMunição: {self.municao}\nStatus: Retirado!\n\nDevolve no fim do serviço!"), ephemeral=True)

class TransferenciaModal(discord.ui.Modal, title="🔄 Solicitar Transferência"):
    de = discord.ui.TextInput(label="De onde você é?", placeholder="Ex: PMDF", max_length=30)
    para = discord.ui.TextInput(label="Para onde quer ir?", placeholder="Ex: PCDF", max_length=30)
    motivo = discord.ui.TextInput(label="Motivo", style=discord.TextStyle.paragraph, max_length=400)
    async def on_submit(self, i: discord.Interaction):
        tid = proto("TRANSF", DB.setdefault("transferencias", []))
        DB["transferencias"].append({"id": tid, "de": str(self.de), "para": str(self.para), "motivo": str(self.motivo), "por": i.user.display_name, "status": "pendente"}); save_db()
        await i.response.send_message(embed=E("🔄 Transferência Solicitada!", f"Protocolo: **{tid}**\nDe: {self.de} → Para: {self.para}\nStatus: Pendente"), ephemeral=True)

class PromocaoModal(discord.ui.Modal, title="⭐ Solicitar Promoção"):
    cargo_atual = discord.ui.TextInput(label="Seu cargo atual", max_length=50)
    cargo_desejado = discord.ui.TextInput(label="Cargo que quer", max_length=50)
    motivo = discord.ui.TextInput(label="Por que você merece?", style=discord.TextStyle.paragraph, max_length=400)
    async def on_submit(self, i: discord.Interaction):
        pid = proto("PROM", DB.setdefault("promocoes", []))
        DB["promocoes"].append({"id": pid, "atual": str(self.cargo_atual), "desejado": str(self.cargo_desejado), "motivo": str(self.motivo), "por": i.user.display_name, "status": "pendente"}); save_db()
        await i.response.send_message(embed=E("⭐ Promoção Solicitada!", f"Protocolo: **{pid}**\nDe: {self.cargo_atual} → Para: {self.cargo_desejado}\nStatus: Pendente - comando vai analisar!"), ephemeral=True)

class FolgaModal(discord.ui.Modal, title="🏖️ Solicitar Folga / Ausência"):
    dias = discord.ui.TextInput(label="Quantos dias?", placeholder="Ex: 2 dias", max_length=20)
    motivo = discord.ui.TextInput(label="Motivo", style=discord.TextStyle.paragraph, max_length=400)
    async def on_submit(self, i: discord.Interaction):
        DB.setdefault("folgas", []).append({"dias": str(self.dias), "motivo": str(self.motivo), "por": i.user.display_name, "data": datetime.datetime.now().strftime("%d/%m %H:%M")}); save_db()
        await i.response.send_message(embed=E("🏖️ Folga Solicitada!", f"Dias: {self.dias}\nMotivo: {self.motivo}\n\nAvisado pro comando! Aproveita a folga!"), ephemeral=True)
        await log_em(i, "avisos-gerais", E("🏖️ Folga", f"Policial: {i.user.mention}\nDias: {self.dias}\nMotivo: {self.motivo}"))

class OperacaoModal(discord.ui.Modal, title="🚨 Solicitar Operação"):
    nome = discord.ui.TextInput(label="Nome da operação", placeholder="Ex: Operação Brasília Segura", max_length=80)
    local = discord.ui.TextInput(label="Local", max_length=80)
    policiais = discord.ui.TextInput(label="Quantos policiais precisa?", placeholder="Ex: 10", max_length=10)
    descricao = discord.ui.TextInput(label="Descrição", style=discord.TextStyle.paragraph, max_length=400)
    async def on_submit(self, i: discord.Interaction):
        oid = proto("OP", DB.setdefault("operacoes", []))
        DB["operacoes"].append({"id": oid, "nome": str(self.nome), "local": str(self.local), "qtd": str(self.policiais), "descricao": str(self.descricao), "por": i.user.display_name, "inscritos": []}); save_db()
        await i.response.send_message(embed=E("🚨 Operação Criada!", f"**{self.nome}**\nLocal: {self.local}\nPrecisa: {self.policiais} policiais\n\nClica em Entrar pra participar!"), view=OperacaoView(oid))

class MultaModal(discord.ui.Modal, title="🧾 Aplicar Multa"):
    cidadao = discord.ui.TextInput(label="Cidadão", max_length=80)
    valor = discord.ui.TextInput(label="Valor da multa", placeholder="Ex: R$ 500", max_length=20)
    motivo = discord.ui.TextInput(label="Motivo", style=discord.TextStyle.paragraph, max_length=300)
    async def on_submit(self, i: discord.Interaction):
        DB.setdefault("multas", []).append({"cidadao": str(self.cidadao), "valor": str(self.valor), "motivo": str(self.motivo), "por": i.user.display_name, "data": datetime.datetime.now().strftime("%d/%m %H:%M")}); save_db()
        await i.response.send_message(embed=E("🧾 Multa Aplicada!", f"Cidadão: {self.cidadao}\nValor: {self.valor}\nMotivo: {self.motivo}\nPor: {i.user.mention}"), ephemeral=True)
        await log_em(i, "registro-de-talões", E("🧾 Multa", f"Cidadão: {self.cidadao}\nValor: {self.valor}\nMotivo: {self.motivo}\nPor: {i.user.mention}"))

class PrisaoModal(discord.ui.Modal, title="🚨 Registrar Prisão"):
    preso = discord.ui.TextInput(label="Nome do preso", max_length=80)
    crime = discord.ui.TextInput(label="Crime", max_length=80)
    tempo = discord.ui.TextInput(label="Tempo de prisão", placeholder="Ex: 30 meses", max_length=20)
    itens = discord.ui.TextInput(label="Itens apreendidos", required=False, max_length=200)
    async def on_submit(self, i: discord.Interaction):
        pid = proto("PRIS", DB.setdefault("prisoes", []))
        DB["prisoes"].append({"id": pid, "preso": str(self.preso), "crime": str(self.crime), "tempo": str(self.tempo), "itens": str(self.itens), "por": i.user.display_name, "data": datetime.datetime.now().strftime("%d/%m %H:%M")}); save_db()
        await i.response.send_message(embed=E("🚨 Prisão Registrada!", f"Protocolo: **{pid}**\nPreso: {self.preso}\nCrime: {self.crime}\nTempo: {self.tempo}\nItens: {self.itens}"), ephemeral=True)
        await log_em(i, "chat-geral-segurança", E(f"🚨 Prisão - {pid}", f"Preso: {self.preso}\nCrime: {self.crime}\nTempo: {self.tempo}\nPor: {i.user.mention}"))

class OperacaoView(discord.ui.View):
    def __init__(self, oid): super().__init__(timeout=None); self.oid = oid
    @discord.ui.button(label="✅ Entrar na Operação", style=discord.ButtonStyle.green)
    async def entrar(self, i: discord.Interaction, b: discord.ui.Button):
        for op in DB.get("operacoes", []):
            if op["id"] == self.oid:
                if i.user.id not in op["inscritos"]:
                    op["inscritos"].append(i.user.id); save_db()
                    await i.response.send_message(f"Entrou na operação **{op['nome']}**! Total: {len(op['inscritos'])}", ephemeral=True)
                else: await i.response.send_message("Já tá dentro!", ephemeral=True)
                return
    @discord.ui.button(label="🚨 Solicitar Reforço", style=discord.ButtonStyle.danger)
    async def reforco(self, i: discord.Interaction, b: discord.ui.Button):
        await i.response.send_message(f"🚨 **REFORÇO SOLICITADO!**\n{i.user.mention} precisa de reforço na operação!\n\n@here - todo mundo que puder, responde!")
    @discord.ui.button(label="📋 Ver Inscritos", style=discord.ButtonStyle.secondary)
    async def ver(self, i: discord.Interaction, b: discord.ui.Button):
        for op in DB.get("operacoes", []):
            if op["id"] == self.oid:
                nomes = []
                for uid in op["inscritos"]:
                    try: u = await bot.fetch_user(uid); nomes.append(f"- {u.display_name}")
                    except: nomes.append(f"- {uid}")
                await i.response.send_message(embed=E(f"🚨 Operação {op['nome']}", f"Inscritos: {len(op['inscritos'])}\n\n" + ("\n".join(nomes) if nomes else "- Ninguém ainda")), ephemeral=True)
                return

class SolicitarView(discord.ui.View):
    def __init__(self): super().__init__(timeout=None)
    @discord.ui.button(label="👮 Solicitar SET", style=discord.ButtonStyle.primary, row=0)
    async def solicitar_set(self, i: discord.Interaction, b: discord.ui.Button): await i.response.send_modal(SetModal())
    @discord.ui.button(label="🚔 Solicitar Viatura", style=discord.ButtonStyle.primary, row=0)
    async def viatura(self, i: discord.Interaction, b: discord.ui.Button): await i.response.send_modal(ViaturaModal())
    @discord.ui.button(label="🔫 Solicitar Armamento", style=discord.ButtonStyle.primary, row=0)
    async def arma(self, i: discord.Interaction, b: discord.ui.Button): await i.response.send_modal(ArmamentoModal())
    @discord.ui.button(label="🔄 Transferência", style=discord.ButtonStyle.secondary, row=1)
    async def transf(self, i: discord.Interaction, b: discord.ui.Button): await i.response.send_modal(TransferenciaModal())
    @discord.ui.button(label="⭐ Promoção", style=discord.ButtonStyle.secondary, row=1)
    async def prom(self, i: discord.Interaction, b: discord.ui.Button): await i.response.send_modal(PromocaoModal())
    @discord.ui.button(label="🏖️ Folga / Ausência", style=discord.ButtonStyle.secondary, row=1)
    async def folga(self, i: discord.Interaction, b: discord.ui.Button): await i.response.send_modal(FolgaModal())
    @discord.ui.button(label="🚨 Operação", style=discord.ButtonStyle.danger, row=2)
    async def operacao(self, i: discord.Interaction, b: discord.ui.Button): await i.response.send_modal(OperacaoModal())
    @discord.ui.button(label="🧾 Multa", style=discord.ButtonStyle.secondary, row=2)
    async def multa(self, i: discord.Interaction, b: discord.ui.Button): await i.response.send_modal(MultaModal())
    @discord.ui.button(label="🚨 Prisão", style=discord.ButtonStyle.danger, row=2)
    async def prisao(self, i: discord.Interaction, b: discord.ui.Button): await i.response.send_modal(PrisaoModal())
    @discord.ui.button(label="📋 Ocorrência", style=discord.ButtonStyle.secondary, row=3)
    async def ocorr(self, i: discord.Interaction, b: discord.ui.Button): await i.response.send_modal(OcorrenciaModal())
    @discord.ui.button(label="📄 Funcional", style=discord.ButtonStyle.secondary, row=3)
    async def func(self, i: discord.Interaction, b: discord.ui.Button): await i.response.send_modal(FuncionalModal())
    @discord.ui.button(label="🚨 Reforço Urgente", style=discord.ButtonStyle.danger, row=3)
    async def reforco(self, i: discord.Interaction, b: discord.ui.Button):
        await i.response.send_message(f"🚨🚨 **REFORÇO URGENTE!**\n{i.user.mention} precisa de reforço AGORA!\n\nTodo mundo que tá em serviço, responde!")

class RankingSSPDFView(discord.ui.View):
    def __init__(self): super().__init__(timeout=None)
    @discord.ui.button(label="🏆 Ranking Policiais", style=discord.ButtonStyle.primary)
    async def ranking(self, i: discord.Interaction, b: discord.ui.Button):
        # Ranking por pontos / ocorrencias / prisoes
        cont = {}
        for o in DB.get("ocorrencias", []): cont[o["por"]] = cont.get(o["por"], 0) + 10
        for p in DB.get("prisoes", []): cont[p["por"]] = cont.get(p["por"], 0) + 30
        for pt in DB.get("pontos", []): cont[pt["policial"]] = cont.get(pt["policial"], 0) + 5
        sorted_rank = sorted(cont.items(), key=lambda x: x[1], reverse=True)[:10]
        txt = "\n".join([f"{n+1}. **{nome}** - {pts} pts" for n, (nome, pts) in enumerate(sorted_rank)]) if sorted_rank else "Ninguém pontuou ainda!"
        await i.response.send_message(embed=E("🏆 Ranking SSPDF - Mais Ativos", txt), ephemeral=True)
    @discord.ui.button(label="📊 Estatísticas do Servidor", style=discord.ButtonStyle.secondary)
    async def stats(self, i: discord.Interaction, b: discord.ui.Button):
        txt = f"👮 Policiais registrados: {len(DB['users'])}\n📋 Ocorrências: {len(DB.get('ocorrencias', []))}\n🚨 Prisões: {len(DB.get('prisoes', []))}\n🧾 Talões: {len(DB.get('taloes', []))}\n👮 SETs solicitados: {len(DB.get('sets', []))}\n🚔 Viaturas: {len(DB.get('viaturas', []))}\n📂 Inquéritos: {len(DB.get('inqueritos', []))}\n⏰ Pontos fechados: {len(DB.get('pontos', []))}\n🚨 Operações: {len(DB.get('operacoes', []))}"
        await i.response.send_message(embed=E("📊 Estatísticas - Servidor Lotado!", txt), ephemeral=True)

# Adiciona botão Solicitar + Ranking na Central existente - via comandos novos
@bot.tree.command(name="solicitar-set", description="Solicitar SET (farda + colete + arma + radio)")
async def solicitar_set_cmd(i: discord.Interaction): await i.response.send_modal(SetModal())
@bot.tree.command(name="solicitar", description="Abrir painel de solicitações - SET, viatura, arma, etc")
async def solicitar_cmd(i: discord.Interaction):
    await i.response.send_message(embed=E("📝 CENTRAL DE SOLICITAÇÕES - SSPDF", "Tudo que tu precisa solicitar, num lugar só!\n\n👮 SET - Farda completa\n🚔 Viatura\n🔫 Armamento\n🔄 Transferência\n⭐ Promoção\n🏖️ Folga\n🚨 Operação / Reforço\n🧾 Multa / Prisão / Ocorrência"), view=SolicitarView())
@bot.tree.command(name="painel-solicitar", description="Abrir painel de solicitações")
async def painel_solicitar(i: discord.Interaction):
    await i.response.send_message(embed=E("📝 Central de Solicitações", "SET, Viatura, Armamento, Transferência, Promoção, Folga, Operação, Multa, Prisão"), view=SolicitarView())
@bot.tree.command(name="solicitar-viatura", description="Solicitar viatura")
async def sol_viatura(i: discord.Interaction): await i.response.send_modal(ViaturaModal())
@bot.tree.command(name="solicitar-armamento", description="Solicitar armamento")
async def sol_arma(i: discord.Interaction): await i.response.send_modal(ArmamentoModal())
@bot.tree.command(name="solicitar-transferencia", description="Solicitar transferência PMDF/PCDF")
async def sol_transf(i: discord.Interaction): await i.response.send_modal(TransferenciaModal())
@bot.tree.command(name="solicitar-promocao", description="Solicitar promoção")
async def sol_prom(i: discord.Interaction): await i.response.send_modal(PromocaoModal())
@bot.tree.command(name="solicitar-folga", description="Solicitar folga / ausência")
async def sol_folga(i: discord.Interaction): await i.response.send_modal(FolgaModal())
@bot.tree.command(name="solicitar-operacao", description="Criar operação")
async def sol_op(i: discord.Interaction): await i.response.send_modal(OperacaoModal())
@bot.tree.command(name="solicitar-reforco", description="Pedir reforço urgente")
async def sol_reforco(i: discord.Interaction):
    await i.response.send_message(f"🚨🚨 **REFORÇO URGENTE!**\n{i.user.mention} precisa de reforço AGORA!\n\nQuem tá em serviço, responde!")
@bot.tree.command(name="aplicar-multa", description="Aplicar multa")
async def aplicar_multa(i: discord.Interaction): await i.response.send_modal(MultaModal())
@bot.tree.command(name="registrar-prisao", description="Registrar prisão")
async def reg_prisao(i: discord.Interaction): await i.response.send_modal(PrisaoModal())
@bot.tree.command(name="ranking-sspdf", description="Ver ranking e estatísticas")
async def ranking_sspdf(i: discord.Interaction):
    await i.response.send_message(embed=E("🏆 Ranking SSPDF", "Quem mais trabalha, mais sobe!\n\nClica pra ver ranking e estatísticas do servidor lotado!"), view=RankingSSPDFView())
@bot.tree.command(name="sets-solicitados", description="Ver SETs solicitados")
async def sets_ver(i: discord.Interaction):
    sets = DB.get("sets", [])
    if not sets: return await i.response.send_message("Nenhum SET solicitado ainda!", ephemeral=True)
    txt = "\n".join([f"{s['id']} - {s['set']} - {s['por']} - {s['status']}" for s in sets[-10:]])
    await i.response.send_message(embed=E("👮 SETs Solicitados", txt), ephemeral=True)
@bot.tree.command(name="viaturas", description="Ver viaturas em uso")
async def viaturas_ver(i: discord.Interaction):
    vtrs = DB.get("viaturas", [])
    if not vtrs: return await i.response.send_message("Nenhuma viatura solicitada!", ephemeral=True)
    txt = "\n".join([f"{v['id']} - {v['tipo']} - {v['por']} - {v['status']}" for v in vtrs[-10:]])
    await i.response.send_message(embed=E("🚔 Viaturas", txt), ephemeral=True)


# ================= PAINEL AUTOMATICO EMBAIXO - SEM BARRA COMANDO =================
DB.setdefault("painel_msgs", {})
async def postar_painel_automatico(canal, embed, view):
    old_id = DB.get("painel_msgs", {}).get(str(canal.id))
    if old_id:
        try:
            old = await canal.fetch_message(old_id)
            await old.delete()
        except: pass
    msg = await canal.send(embed=embed, view=view)
    DB["painel_msgs"][str(canal.id)] = msg.id
    save_db()
    return msg

async def postar_todos_paineis_automaticos():
    for guild in bot.guilds:
        for canal in guild.text_channels:
            nome = canal.name.lower()
            try:
                if "bate-ponto" in nome and "registro" not in nome and "resumo" not in nome and "abertura" not in nome and "pausa" not in nome and "fechamento" not in nome:
                    await postar_painel_automatico(canal, E("⏰ BATE-PONTO SSPDF", "Em serviço agora: 0\n\nNão precisa digitar comando! Só clicar aqui embaixo 👇\n\n🟢 Abrir Ponto - entra em serviço\n⏸️ Pausa - dá uma pausa\n▶️ Retomar / Resumo - volta e vê resumo\n🔴 Fechar Ponto - sai de serviço"), BatePontoView())
                elif "solicitar-funcional" in nome:
                    await postar_painel_automatico(canal, E("📝 CENTRAL DE SOLICITAÇÕES - SSPDF", "Não precisa digitar comando! Só clicar aqui embaixo 👇\n\n👮 SET - 🚔 Viatura - 🔫 Armamento - 🔄 Transferência - ⭐ Promoção - 🏖️ Folga - 🚨 Operação - 🧾 Multa - 🚨 Prisão"), SolicitarView())
                elif "chat-pcdf" in nome:
                    await postar_painel_automatico(canal, E("🔵 PCDF - Painel Automático", "Não precisa digitar comando! Só clicar aqui embaixo 👇"), PCDFView())
                elif "bate-papo-tropa" in nome:
                    await postar_painel_automatico(canal, E("🟢 PMDF - Painel Automático", "Não precisa digitar comando! Só clicar aqui embaixo 👇"), PMDFView())
                elif "chat-geral-segurança" in nome:
                    await postar_painel_automatico(canal, E("🛡️ CENTRO INTEGRADO - Painel Automático", "Não precisa digitar comando! Só clicar aqui embaixo 👇"), CentroView())
            except Exception as e:
                print(f"Não consegui postar painel em #{canal.name}: {e}")

@bot.event
async def on_message(message):
    if message.author.bot: return
    nome = message.channel.name.lower() if hasattr(message.channel, 'name') else ""
    info = painel_para_canal(message.channel.name) if hasattr(message.channel, 'name') else None
    if info:
        await asyncio.sleep(2)
        try:
            titulo, desc, view = info
            await postar_painel_automatico(message.channel, E(titulo, desc), view)
        except: pass
    await bot.process_commands(message)


# ================= CARGOS REAIS DO SERVIDOR - REGISTRADO DAS FOTOS =================
CARGOS_SSPDF = {
    "🏛️ GOVERNO / SSP-DF": ["Governador do DF", "Ministro da Segurança Pública", "Secretário de Segurança Pública", "Subsecretário de Segurança", "Corregedor-Geral (SSP-DF)", "Assessor / Gabinete SSP", "GOVERNO DO DISTRITO FEDERAL", "Sistema Integrado (Bots)", "Alto Comando / Diretoria Geral", "Servidor Público Integrado", "ADM"],
    "🟢 PMDF": ["Comando Geral PMDF", "Oficial Superior (PMDF)", "Oficial Subalterno (PMDF)", "Praça Graduado (PMDF)", "Praça / Operacional (PMDF)", "Polícia Militar (PMDF)", "BOPE (Operações Especiais)", "ROTAM (Rondas Ostensivas)", "BPChoque (Choque)", "BAVOP (Apoio Aéreo)", "GTAM / RPMon (Motopatrulhamento)"],
    "🟡 PRF": ["Polícia Rodoviária Federal", "Superintendente PRF", "Inspetor / Chefe de Delegacia", "Policial Rodoviário Federal", "GTR / Motopoliciamento PRF"],
    "🔵 PCDF": ["Polícia Civil (PCDF)", "Delegado-Geral (PCDF)", "Investigador / Agente (PCDF)", "Escrivão de Polícia (PCDF)", "Perito Criminal / IML (PCDF)", "DOE (Divisão de Operações Especiais)"],
    "🔴 CBMDF": ["Corpo de Bombeiros (CBMDF)", "Comando Geral CBMDF", "Oficial CBMDF", "Praça / Bombeiro Militar"],
    "🟠 SAMU-DF": ["SAMU-DF", "Diretoria Geral SAMU-DF", "Médico / Regulador (SAMU)", "Enfermeiro / Socorrista (SAMU)", "Condutor / Estagiário (SAMU)"],
    "🟡 DETRAN-DF": ["DETRAN-DF", "Diretoria Geral DETRAN-DF", "Agente de Trânsito (DETRAN)"],
    "⭐ PATENTES / HIERARQUIA": ["Coronel", "Tenente-Coronel", "Major", "Capitão", "1º Tenente", "2º Tenente", "Aspirante a Oficial", "Cadete / Aluno Oficial", "Aluno Sargento", "Aluno Cabo", "Aluno Soldado", "Subtenente", "1º Sargento", "2º Sargento", "3º Sargento", "Cabo", "Soldado", "Conscrito / Recruta"],
    "📦 SET / CORREGEDORIA": ["Responsavel set", "Responsável set", "ESPERANDO SET", "CORREGEDORIA PM", "CORREGEDORIA PCDF", "CORREGEDORIA CBM-DF", "CORREGEDORIA DETRAN-DF", "CORREGEDORIA SAMU"],
}
def hierarquia_texto():
    txt = ""
    for grupo, cargos in CARGOS_SSPDF.items():
        txt += f"\n**{grupo}**\n" + "\n".join([f"• {c}" for c in cargos]) + "\n"
    return txt

def achar_cargo(guild, nome_busca):
    nome_busca = nome_busca.lower()
    melhor = None
    for r in guild.roles:
        if nome_busca in r.name.lower() or r.name.lower() in nome_busca:
            if melhor is None or len(r.name) < len(melhor.name): melhor = r
    return melhor

# ================= VIEWS ESPECIFICAS POR CORPORAÇÃO =================
class BOPEView(discord.ui.View):
    def __init__(self): super().__init__(timeout=None)
    @discord.ui.button(label="🚨 Operação BOPE", style=discord.ButtonStyle.danger, row=0)
    async def op(self, i: discord.Interaction, b: discord.ui.Button): await i.response.send_modal(OperacaoModal())
    @discord.ui.button(label="👮 Solicitar SET BOPE", style=discord.ButtonStyle.primary, row=0)
    async def setb(self, i: discord.Interaction, b: discord.ui.Button): await i.response.send_modal(SetModal())
    @discord.ui.button(label="⏰ Bate-Ponto", style=discord.ButtonStyle.green, row=0)
    async def ponto(self, i: discord.Interaction, b: discord.ui.Button): await i.response.send_message(embed=E("⏰ BATE-PONTO", "Clica aqui embaixo!"), view=BatePontoView(), ephemeral=True)
    @discord.ui.button(label="📋 Ocorrência", style=discord.ButtonStyle.secondary, row=1)
    async def ocorr(self, i: discord.Interaction, b: discord.ui.Button): await i.response.send_modal(OcorrenciaModal())

class SAMUView(discord.ui.View):
    def __init__(self): super().__init__(timeout=None)
    @discord.ui.button(label="🚑 Solicitar Atendimento SAMU", style=discord.ButtonStyle.danger, row=0)
    async def atend(self, i: discord.Interaction, b: discord.ui.Button): await i.response.send_modal(OcorrenciaModal())
    @discord.ui.button(label="⏰ Bate-Ponto SAMU", style=discord.ButtonStyle.green, row=0)
    async def ponto(self, i: discord.Interaction, b: discord.ui.Button): await i.response.send_message(embed=E("⏰ BATE-PONTO SAMU", "Clica!"), view=BatePontoView(), ephemeral=True)
    @discord.ui.button(label="👮 Solicitar SET SAMU", style=discord.ButtonStyle.primary, row=0)
    async def setb(self, i: discord.Interaction, b: discord.ui.Button): await i.response.send_modal(SetModal())

class CBMDFView(discord.ui.View):
    def __init__(self): super().__init__(timeout=None)
    @discord.ui.button(label="🔥 Ocorrência Bombeiros", style=discord.ButtonStyle.danger, row=0)
    async def ocorr(self, i: discord.Interaction, b: discord.ui.Button): await i.response.send_modal(OcorrenciaModal())
    @discord.ui.button(label="👮 Solicitar SET CBMDF", style=discord.ButtonStyle.primary, row=0)
    async def setb(self, i: discord.Interaction, b: discord.ui.Button): await i.response.send_modal(SetModal())
    @discord.ui.button(label="⏰ Bate-Ponto", style=discord.ButtonStyle.green, row=0)
    async def ponto(self, i: discord.Interaction, b: discord.ui.Button): await i.response.send_message(embed=E("⏰ BATE-PONTO", "Clica!"), view=BatePontoView(), ephemeral=True)

class PRFView(discord.ui.View):
    def __init__(self): super().__init__(timeout=None)
    @discord.ui.button(label="🧾 Multa PRF", style=discord.ButtonStyle.primary, row=0)
    async def multa(self, i: discord.Interaction, b: discord.ui.Button): await i.response.send_modal(MultaModal())
    @discord.ui.button(label="🚔 Solicitar Viatura PRF", style=discord.ButtonStyle.secondary, row=0)
    async def vtr(self, i: discord.Interaction, b: discord.ui.Button): await i.response.send_modal(ViaturaModal())
    @discord.ui.button(label="👮 Solicitar SET PRF", style=discord.ButtonStyle.primary, row=0)
    async def setb(self, i: discord.Interaction, b: discord.ui.Button): await i.response.send_modal(SetModal())
    @discord.ui.button(label="⏰ Bate-Ponto", style=discord.ButtonStyle.green, row=1)
    async def ponto(self, i: discord.Interaction, b: discord.ui.Button): await i.response.send_message(embed=E("⏰ BATE-PONTO", "Clica!"), view=BatePontoView(), ephemeral=True)

class DETRANView(discord.ui.View):
    def __init__(self): super().__init__(timeout=None)
    @discord.ui.button(label="🧾 Multa DETRAN", style=discord.ButtonStyle.primary, row=0)
    async def multa(self, i: discord.Interaction, b: discord.ui.Button): await i.response.send_modal(MultaModal())
    @discord.ui.button(label="👮 Solicitar SET DETRAN", style=discord.ButtonStyle.primary, row=0)
    async def setb(self, i: discord.Interaction, b: discord.ui.Button): await i.response.send_modal(SetModal())
    @discord.ui.button(label="⏰ Bate-Ponto", style=discord.ButtonStyle.green, row=0)
    async def ponto(self, i: discord.Interaction, b: discord.ui.Button): await i.response.send_message(embed=E("⏰ BATE-PONTO", "Clica!"), view=BatePontoView(), ephemeral=True)

class CorregedoriaView(discord.ui.View):
    def __init__(self): super().__init__(timeout=None)
    @discord.ui.button(label="🚨 Abrir Corregedoria", style=discord.ButtonStyle.danger, row=0)
    async def abrir(self, i: discord.Interaction, b: discord.ui.Button): await i.response.send_modal(CorregedoriaModal())
    @discord.ui.button(label="📋 Ver Logs", style=discord.ButtonStyle.secondary, row=0)
    async def logs(self, i: discord.Interaction, b: discord.ui.Button):
        lst = DB.get("corregedoria", [])
        if not lst: return await i.response.send_message("Nenhum caso!", ephemeral=True)
        await i.response.send_message(embed=E("📋 Corregedoria - Casos", "\n".join([f"{x['id']} - {x['denunciado']} - {x['status']}" for x in lst[-10:]])), ephemeral=True)

# ================= MAPA COMPLETO: CANAL -> TELINHA AUTOMATICA =================
def painel_para_canal(nome_canal):
    n = nome_canal.lower()
    # Retorna (titulo, descricao, view)
    if "bate-ponto" in n and "registro" not in n: return ("⏰ BATE-PONTO SSPDF", "Não precisa digitar comando! Só clicar aqui embaixo 👇\n\n🟢 Abrir Ponto\n⏸️ Pausa\n▶️ Retomar / Resumo\n🔴 Fechar Ponto", BatePontoView())
    if "solicitar-set" in n or "set" in n and "solicitar" in n: return ("👮 PAINEL SET", "Não precisa digitar comando! Só clicar aqui embaixo 👇\n\nSolicita teu SET, espera aprovar, retira!", SolicitarView())
    if "solicitar-funcional" in n: return ("📝 CENTRAL DE SOLICITAÇÕES", "Não precisa digitar comando! Só clicar 👇\n\nSET - Viatura - Armamento - Transferência - Promoção - Folga - Operação - Multa - Prisão", SolicitarView())
    if "solicitar" in n: return ("📝 CENTRAL DE SOLICITAÇÕES", "Não precisa digitar comando! Só clicar 👇", SolicitarView())
    if "viatura" in n: return ("🚔 PAINEL VIATURA", "Só clicar aqui embaixo 👇", SolicitarView())
    if "armamento" in n: return ("🔫 PAINEL ARMAMENTO", "Só clicar aqui embaixo 👇", SolicitarView())
    if "corregedoria" in n and "log" not in n and "análise" not in n: return ("🚨 CORREGEDORIA", "Só clicar aqui embaixo 👇 - Denúncia anônima e segura", CorregedoriaView())
    if "nomeação" in n or "nomeacao" in n: return ("📜 NOMEAÇÃO E POSSE", "Só clicar aqui embaixo 👇", PortariaView())
    if "inquérito" in n or "inquerito" in n: return ("📂 INQUÉRITOS POLICIAIS", "Só clicar aqui embaixo 👇", PCDFView())
    if "talões" in n or "taloes" in n: return ("🧾 REGISTRO DE TALÕES", "Só clicar aqui embaixo 👇", PMDFView())
    if "boletim" in n: return ("📢 BOLETIM GERAL PMDF", "Só clicar aqui embaixo 👇", PMDFView())
    if "mural" in n: return ("🖼️ MURAL OPERACIONAL", "Só clicar aqui embaixo 👇", PMDFView())
    if "sugesto" in n: return ("💡 SUGESTÕES", "Só clicar aqui embaixo 👇", PCDFView())
    if "galeria" in n: return ("🖼️ GALERIA OPERACIONAL", "Só clicar aqui embaixo 👇", PCDFView())
    if "chat-pcdf" in n: return ("🔵 PCDF - Painel Automático", "Só clicar aqui embaixo 👇", PCDFView())
    if "bate-papo-tropa" in n: return ("🟢 PMDF - Painel Automático", "Só clicar aqui embaixo 👇", PMDFView())
    if "chat-geral-segurança" in n or "chat-geral" in n: return ("🛡️ CENTRO INTEGRADO - Painel Automático", "Só clicar aqui embaixo 👇", CentroView())
    if "bope" in n: return ("🦅 BOPE - Painel Automático", "Só clicar aqui embaixo 👇", BOPEView())
    if "rotam" in n: return ("⚡ ROTAM - Painel Automático", "Só clicar aqui embaixo 👇", BOPEView())
    if "samu" in n: return ("🚑 SAMU-DF - Painel Automático", "Só clicar aqui embaixo 👇", SAMUView())
    if "bombeiro" in n or "cbmdf" in n: return ("🔥 CBMDF - Painel Automático", "Só clicar aqui embaixo 👇", CBMDFView())
    if "prf" in n or "rodovi" in n: return ("🟡 PRF - Painel Automático", "Só clicar aqui embaixo 👇", PRFView())
    if "detran" in n or "trânsito" in n or "transito" in n: return ("🟡 DETRAN-DF - Painel Automático", "Só clicar aqui embaixo 👇", DETRANView())
    if "boas-vindas" in n: return ("🏛️ BOAS-VINDAS SSPDF", "Bem-vindo! Só clicar aqui embaixo 👇", PortariaView())
    if "avisos" in n: return ("📢 AVISOS", "Fica de olho aqui! Painel embaixo 👇", CentroView())
    if "reunião" in n or "reuniao" in n: return ("🎤 REUNIÃO GERAL", "Só clicar aqui embaixo 👇", CentroView())
    if "hierarquia" in n: return ("🏆 HIERARQUIA SSPDF", "Só clicar aqui embaixo 👇 - Ver todos os cargos", PCDFView())
    if "regras" in n or "regulamento" in n: return ("📜 REGRAS / REGULAMENTO", "Só clicar aqui embaixo 👇", PMDFView())
    if "operacao" in n or "operação" in n: return ("🚨 OPERAÇÕES", "Só clicar aqui embaixo 👇", SolicitarView())
    if "ranking" in n: return ("🏆 RANKING SSPDF", "Só clicar aqui embaixo 👇", RankingSSPDFView())
    if "afk" in n: return ("💤 AFK", "Só clicar aqui embaixo 👇", CentroView())
    return None

# Sobrescreve postar_todos para usar o mapa completo
async def postar_todos_paineis_automaticos_completo():
    for guild in bot.guilds:
        for canal in guild.text_channels:
            info = painel_para_canal(canal.name)
            if info:
                titulo, desc, view = info
                try: await postar_painel_automatico(canal, E(titulo, desc), view)
                except Exception as e: print(f"Erro painel #{canal.name}: {e}")

# ================= COMANDOS /painel-xxx - CADA UM COM SUA TELINHA =================
@bot.tree.command(name="painel-set", description="Abrir telinha de solicitar SET")
async def painel_set(i: discord.Interaction): await i.response.send_message(embed=E("👮 PAINEL SET", "Solicita teu SET aqui embaixo 👇\n\nFarda + Colete + Arma + Rádio\n\nStatus: ESPERANDO SET -> Aprovado -> Entregue"), view=SolicitarView())
@bot.tree.command(name="painel-viatura", description="Abrir telinha de viatura")
async def painel_viatura(i: discord.Interaction): await i.response.send_message(embed=E("🚔 PAINEL VIATURA", "Solicita viatura aqui embaixo 👇"), view=SolicitarView())
@bot.tree.command(name="painel-armamento", description="Abrir telinha de armamento")
async def painel_armamento(i: discord.Interaction): await i.response.send_message(embed=E("🔫 PAINEL ARMAMENTO", "Solicita armamento aqui embaixo 👇"), view=SolicitarView())
@bot.tree.command(name="painel-transferencia", description="Abrir telinha de transferência")
async def painel_transf(i: discord.Interaction): await i.response.send_message(embed=E("🔄 PAINEL TRANSFERÊNCIA", "PMDF <-> PCDF <-> CBMDF <-> SAMU <-> DETRAN <-> PRF"), view=SolicitarView())
@bot.tree.command(name="painel-promocao", description="Abrir telinha de promoção")
async def painel_prom(i: discord.Interaction): await i.response.send_message(embed=E("⭐ PAINEL PROMOÇÃO", "Pede tua promoção aqui embaixo 👇"), view=SolicitarView())
@bot.tree.command(name="painel-folga", description="Abrir telinha de folga")
async def painel_folga(i: discord.Interaction): await i.response.send_message(embed=E("🏖️ PAINEL FOLGA", "Pede folga aqui embaixo 👇"), view=SolicitarView())
@bot.tree.command(name="painel-operacao", description="Abrir telinha de operação")
async def painel_op(i: discord.Interaction): await i.response.send_message(embed=E("🚨 PAINEL OPERAÇÃO", "Cria operação / entra / pede reforço aqui embaixo 👇"), view=SolicitarView())
@bot.tree.command(name="painel-multa", description="Abrir telinha de multa")
async def painel_multa(i: discord.Interaction): await i.response.send_message(embed=E("🧾 PAINEL MULTA", "Aplica multa aqui embaixo 👇"), view=SolicitarView())
@bot.tree.command(name="painel-prisao", description="Abrir telinha de prisão")
async def painel_prisao(i: discord.Interaction): await i.response.send_message(embed=E("🚨 PAINEL PRISÃO", "Registra prisão aqui embaixo 👇"), view=SolicitarView())
@bot.tree.command(name="painel-ocorrencia", description="Abrir telinha de ocorrência")
async def painel_ocorr(i: discord.Interaction): await i.response.send_message(embed=E("📋 PAINEL OCORRÊNCIA", "Registra ocorrência aqui embaixo 👇"), view=SolicitarView())
@bot.tree.command(name="painel-corregedoria", description="Abrir telinha da corregedoria")
async def painel_corr(i: discord.Interaction): await i.response.send_message(embed=E("🚨 PAINEL CORREGEDORIA", "Denuncia aqui embaixo 👇 - PM / PCDF / CBMDF / DETRAN / SAMU"), view=CorregedoriaView())
@bot.tree.command(name="painel-funcional", description="Abrir telinha de funcional")
async def painel_func(i: discord.Interaction): await i.response.send_message(embed=E("📄 PAINEL FUNCIONAL", "Solicita funcional aqui embaixo 👇"), view=PortariaView())
@bot.tree.command(name="painel-nomeacao", description="Abrir telinha de nomeação")
async def painel_nome(i: discord.Interaction): await i.response.send_message(embed=E("📜 PAINEL NOMEAÇÃO", "Nomeação aqui embaixo 👇"), view=PortariaView())
@bot.tree.command(name="painel-inquerito", description="Abrir telinha de inquérito")
async def painel_inq(i: discord.Interaction): await i.response.send_message(embed=E("📂 PAINEL INQUÉRITO", "Abre inquérito aqui embaixo 👇"), view=PCDFView())
@bot.tree.command(name="painel-talao", description="Abrir telinha de talão")
async def painel_talao(i: discord.Interaction): await i.response.send_message(embed=E("🧾 PAINEL TALÃO", "Registra talão aqui embaixo 👇"), view=PMDFView())
@bot.tree.command(name="painel-boletim", description="Abrir telinha de boletim")
async def painel_boletim(i: discord.Interaction): await i.response.send_message(embed=E("📢 PAINEL BOLETIM", "Publica boletim aqui embaixo 👇"), view=PMDFView())
@bot.tree.command(name="painel-sugestao", description="Abrir telinha de sugestão")
async def painel_sug(i: discord.Interaction): await i.response.send_message(embed=E("💡 PAINEL SUGESTÃO", "Manda sugestão aqui embaixo 👇"), view=PCDFView())
@bot.tree.command(name="painel-bope", description="Abrir telinha BOPE")
async def painel_bope(i: discord.Interaction): await i.response.send_message(embed=E("🦅 PAINEL BOPE", "Operação BOPE aqui embaixo 👇"), view=BOPEView())
@bot.tree.command(name="painel-rotam", description="Abrir telinha ROTAM")
async def painel_rotam(i: discord.Interaction): await i.response.send_message(embed=E("⚡ PAINEL ROTAM", "Operação ROTAM aqui embaixo 👇"), view=BOPEView())
@bot.tree.command(name="painel-samu", description="Abrir telinha SAMU")
async def painel_samu(i: discord.Interaction): await i.response.send_message(embed=E("🚑 PAINEL SAMU", "Atendimento SAMU aqui embaixo 👇"), view=SAMUView())
@bot.tree.command(name="painel-cbmdf", description="Abrir telinha Bombeiros")
async def painel_cbmdf(i: discord.Interaction): await i.response.send_message(embed=E("🔥 PAINEL CBMDF", "Ocorrência Bombeiros aqui embaixo 👇"), view=CBMDFView())
@bot.tree.command(name="painel-prf", description="Abrir telinha PRF")
async def painel_prf(i: discord.Interaction): await i.response.send_message(embed=E("🟡 PAINEL PRF", "Multa / Viatura PRF aqui embaixo 👇"), view=PRFView())
@bot.tree.command(name="painel-detran", description="Abrir telinha DETRAN")
async def painel_detran(i: discord.Interaction): await i.response.send_message(embed=E("🟡 PAINEL DETRAN", "Multa DETRAN aqui embaixo 👇"), view=DETRANView())
@bot.tree.command(name="painel-cargos", description="Abrir telinha de cargos / hierarquia")
async def painel_cargos(i: discord.Interaction): await i.response.send_message(embed=E("🏆 HIERARQUIA SSPDF - TODOS OS CARGOS", hierarquia_texto()[:3500]), view=PCDFView())
@bot.tree.command(name="painel-ranking", description="Abrir telinha de ranking")
async def painel_ranking(i: discord.Interaction): await i.response.send_message(embed=E("🏆 RANKING SSPDF", "Ranking aqui embaixo 👇"), view=RankingSSPDFView())
@bot.tree.command(name="painel-reforco", description="Abrir telinha de reforço")
async def painel_reforco(i: discord.Interaction): await i.response.send_message(embed=E("🚨 REFORÇO", "Pede reforço aqui embaixo 👇"), view=SolicitarView())

# ================= CARGOS - COMANDOS COM OS CARGOS REAIS =================
@bot.tree.command(name="hierarquia", description="Ver todos os cargos do servidor")
async def hierarquia_cmd(i: discord.Interaction):
    await i.response.send_message(embed=E("🏆 HIERARQUIA SSPDF - TODOS OS CARGOS", hierarquia_texto()[:3500]))
@bot.tree.command(name="meu-cargo", description="Ver teus cargos")
async def meu_cargo(i: discord.Interaction):
    cargos = [r.name for r in i.user.roles if r.name != "@everyone"]
    await i.response.send_message(embed=E(f"👮 Teus Cargos - {i.user.display_name}", "\n".join([f"• {c}" for c in cargos]) if cargos else "Tu não tem cargo ainda! Pede teu SET!"), ephemeral=True)
@bot.tree.command(name="setar-cargo", description="Dar cargo pra alguém (comando)")
@app_commands.describe(membro="Quem vai receber", cargo="Nome do cargo - ex: Soldado, Cabo, ESPERANDO SET")
async def setar_cargo(i: discord.Interaction, membro: discord.Member, cargo: str):
    if not is_mod(i): return await i.response.send_message("Só comando!", ephemeral=True)
    role = achar_cargo(i.guild, cargo)
    if not role: return await i.response.send_message(f"Cargo '{cargo}' não achei! Vê /hierarquia", ephemeral=True)
    await membro.add_roles(role)
    await i.response.send_message(f"✅ {membro.mention} recebeu o cargo **{role.name}** por {i.user.mention}!")
@bot.tree.command(name="remover-cargo", description="Tirar cargo de alguém")
@app_commands.describe(membro="Quem vai perder", cargo="Nome do cargo")
async def remover_cargo(i: discord.Interaction, membro: discord.Member, cargo: str):
    if not is_mod(i): return await i.response.send_message("Só comando!", ephemeral=True)
    role = achar_cargo(i.guild, cargo)
    if not role: return await i.response.send_message("Não achei esse cargo!", ephemeral=True)
    await membro.remove_roles(role)
    await i.response.send_message(f"❌ {membro.mention} perdeu o cargo **{role.name}**!")
@bot.tree.command(name="promover", description="Promover alguém")
@app_commands.describe(membro="Quem vai ser promovido", novo_cargo="Novo cargo - ex: Cabo, Sargento")
async def promover_cmd(i: discord.Interaction, membro: discord.Member, novo_cargo: str):
    if not is_mod(i): return await i.response.send_message("Só comando!", ephemeral=True)
    role = achar_cargo(i.guild, novo_cargo)
    if not role: return await i.response.send_message("Não achei esse cargo!", ephemeral=True)
    await membro.add_roles(role)
    await i.response.send_message(f"⭐ {membro.mention} foi **PROMOVIDO** para **{role.name}** por {i.user.mention}! Parabéns! 🎉")
    await log_em(i, "nomeação-e-posse", E("⭐ Promoção", f"{membro.mention} promovido para **{role.name}** por {i.user.mention}"))
@bot.tree.command(name="rebaixar", description="Rebaixar alguém")
@app_commands.describe(membro="Quem vai ser rebaixado", cargo="Cargo pra tirar")
async def rebaixar_cmd(i: discord.Interaction, membro: discord.Member, cargo: str):
    if not is_mod(i): return await i.response.send_message("Só comando!", ephemeral=True)
    role = achar_cargo(i.guild, cargo)
    if role: await membro.remove_roles(role)
    await i.response.send_message(f"⬇️ {membro.mention} foi rebaixado! Cargo removido: **{cargo}**")
@bot.tree.command(name="membros-cargo", description="Ver quem tem um cargo")
@app_commands.describe(cargo="Nome do cargo - ex: BOPE, Soldado")
async def membros_cargo(i: discord.Interaction, cargo: str):
    role = achar_cargo(i.guild, cargo)
    if not role: return await i.response.send_message("Não achei esse cargo!", ephemeral=True)
    membros = [m.display_name for m in role.members[:20]]
    await i.response.send_message(embed=E(f"👥 Membros - {role.name} ({len(role.members)})", "\n".join([f"• {m}" for m in membros]) if membros else "Ninguém tem esse cargo ainda!"), ephemeral=True)
@bot.tree.command(name="esperando-set", description="Ver quem tá esperando SET")
async def esperando_set(i: discord.Interaction):
    role = achar_cargo(i.guild, "ESPERANDO SET")
    if role and role.members:
        await i.response.send_message(embed=E("⏳ ESPERANDO SET", "\n".join([f"• {m.mention} - {m.display_name}" for m in role.members])), ephemeral=True)
    else:
        sets = [s for s in DB.get("sets", []) if s["status"] == "pendente"]
        if not sets: return await i.response.send_message("Ninguém esperando SET! 🎉", ephemeral=True)
        await i.response.send_message(embed=E("⏳ ESPERANDO SET", "\n".join([f"{s['id']} - {s['set']} - {s['por']} - {s['status']}" for s in sets])), ephemeral=True)
@bot.tree.command(name="postar-todos-paineis", description="Postar painel automatico em todos os canais (admin)")
async def postar_todos(i: discord.Interaction):
    if not is_admin(i): return await i.response.send_message("Só admin!", ephemeral=True)
    await i.response.send_message("Postando painel em TODOS os canais... 📌", ephemeral=True)
    await postar_todos_paineis_automaticos_completo()
    await i.followup.send("Pronto! Painel em todos os canais! ✅", ephemeral=True)

if __name__=="__main__":
    if not TOKEN: print("COLA TEU TOKEN NA LINHA TOKEN = '' LA EM CIMA")

bot.run("")