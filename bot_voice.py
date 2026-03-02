import discord
from discord.ext import commands
import asyncio
import os
import yt_dlp
import datetime
import sys

# --- الإعدادات الفاخرة V200 (The Masterpiece) ---
TOKEN = "MTQyMTkyMDYxNjM4MjIwNTk2Mg.GSLwWk.pBx7Abp_bUuzO5T5K4O20cf62H_GQqBQx0B9dA"
CONTROL_PANEL_CHANNEL_ID = 1477127381268566261
FFMPEG_PATH = r"C:\Users\RRRRRRRRRRRRRRRRRRRR\Desktop\ADS\ffmpeg_extracted\ffmpeg-8.0.1-essentials_build\bin\ffmpeg.exe"

if not os.path.exists(FFMPEG_PATH):
    FFMPEG_PATH = "ffmpeg"

YDL_OPTIONS = {
    'format': 'bestaudio/best',
    'extractaudio': True,
    'audioformat': 'mp3',
    'outtmpl': '%(extractor)s-%(id)s-%(title)s.%(ext)s',
    'restrictfilenames': True,
    'noplaylist': True,
    'nocheckcertificate': True,
    'quiet': True,
    'no_warnings': True,
    'default_search': 'auto',
    'source_address': '0.0.0.0',
}

FFMPEG_OPTIONS = {
    'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5',
    'options': '-vn',
}

intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)
players = {}

# --- محرك التشغيل المتقدم (Advanced Music Core) ---

class MusicPlayer:
    def __init__(self, guild):
        self.guild = guild
        self.queue = asyncio.Queue()
        self.next = asyncio.Event()
        self.vc = None
        self.current = None
        self.volume = 0.5
        self.loop = False
        self.last_panel = None
        bot.loop.create_task(self.player_loop())

    async def player_loop(self):
        await bot.wait_until_ready()
        while not bot.is_closed():
            self.next.clear()
            try:
                # انتظار 15 دقيقة قبل المغادرة إذا لم يتم تشغيل شيء
                async with asyncio.timeout(900):
                    source = await self.queue.get()
            except asyncio.TimeoutError:
                if self.vc: await self.vc.disconnect()
                return

            self.current = source
            if not self.vc or not self.vc.is_connected():
                if source.get('channel'):
                    try: self.vc = await source['channel'].connect()
                    except: pass

            if not self.vc: continue

            try:
                self.vc.play(discord.FFmpegPCMAudio(source['url'], executable=FFMPEG_PATH, **FFMPEG_OPTIONS), 
                           after=lambda _: bot.loop.call_soon_threadsafe(self.next.set))
                
                self.vc.source = discord.PCMVolumeTransformer(self.vc.source)
                self.vc.source.volume = self.volume
                
                await self.update_panel()
                await self.next.wait()

                if self.loop: await self.queue.put(source)
            except Exception as e:
                print(f"Error: {e}")
            
            self.current = None
            await self.update_panel()

    async def update_panel(self):
        channel = bot.get_channel(CONTROL_PANEL_CHANNEL_ID)
        if not channel:
            try: channel = await bot.fetch_channel(CONTROL_PANEL_CHANNEL_ID)
            except: return

        embed = discord.Embed(
            title="🔱 نظام التحكم الأسطوري V200 🛡️",
            description="**🚀 مركز القيادة الموسيقي المطور**\nاستمتع بتجربة أداء مذهلة وبدون أي مشاكل.",
            color=0x2b2d31,
            timestamp=datetime.datetime.now()
        )

        if self.current:
            embed.set_thumbnail(url=self.current.get('thumbnail'))
            embed.add_field(name="🎵 يعمل حالياً", value=f"**[{self.current['title']}]({self.current['webpage_url']})**", inline=False)
            status = "⏯️" if not (self.vc and self.vc.is_paused()) else "⏸️"
            loop_val = "✅" if self.loop else "❌"
            embed.add_field(name="🔊 الصوت", value=f"`{int(self.volume*100)}%`", inline=True)
            embed.add_field(name="🔄 التكرار", value=f"`{loop_val}`", inline=True)
            embed.add_field(name="⚡ الحالة", value=f"`{status}`", inline=True)
            embed.set_footer(text=f"مدة المقطع: {self.current.get('duration_string', '??')}")
        else:
            embed.description = "👑 **الملك في وضع الاستعداد...**\n\n> استخدم الأزرار أدناه للتحكم الكامل."
            embed.set_image(url="https://c.tenor.com/y26Y_N2YpREAAAAC/music-visualizer.gif")

        view = PremiumMusicView(self)

        if self.last_panel:
            try:
                await self.last_panel.edit(embed=embed, view=view)
                return
            except: pass

        # تنظيف الغرفة
        try:
            async for m in channel.history(limit=5):
                if m.author == bot.user: await m.delete()
        except: pass

        self.last_panel = await channel.send(embed=embed, view=view)

# --- لوحة التحكم المتطورة (Premium UI) ---

class ChannelSelect(discord.ui.Select):
    def __init__(self, player):
        self.player = player
        options = []
        for vc in player.guild.voice_channels[:25]:
            options.append(discord.SelectOption(label=f"روم {vc.name}", value=str(vc.id), emoji="\U0001f50a"))
        if not options: options.append(discord.SelectOption(label="لا يوجد رومات", value="0"))
        super().__init__(placeholder="📡 انقل البوت لأي روم...", options=options, row=0)

    async def callback(self, interaction: discord.Interaction):
        if self.values[0] == "0": return await interaction.response.defer()
        channel = bot.get_channel(int(self.values[0]))
        if self.player.vc and self.player.vc.is_connected():
            await self.player.vc.move_to(channel)
        else:
            self.player.vc = await channel.connect()
        await interaction.response.send_message(f"✅ تم الدخول إلى: **{channel.name}**", ephemeral=True)
        await self.player.update_panel()

class PremiumMusicView(discord.ui.View):
    def __init__(self, player):
        super().__init__(timeout=None)
        self.player = player
        self.add_item(ChannelSelect(player))

    # الصف الأول: التشغيل
    @discord.ui.button(label="إيقاف مؤقت/استئناف", style=discord.ButtonStyle.secondary, emoji="⏯️", row=1)
    async def toggle(self, interaction, button):
        if self.player.vc:
            if self.player.vc.is_paused(): self.player.vc.resume()
            else: self.player.vc.pause()
        await self.player.update_panel()
        await interaction.response.defer()

    @discord.ui.button(label="تخطي", style=discord.ButtonStyle.secondary, emoji="⏭️", row=1)
    async def skip(self, interaction, button):
        if self.player.vc: self.player.vc.stop()
        await interaction.response.defer()

    @discord.ui.button(label="تكرار", style=discord.ButtonStyle.secondary, emoji="🔁", row=1)
    async def loop(self, interaction, button):
        self.player.loop = not self.player.loop
        await self.player.update_panel()
        await interaction.response.defer()

    # الصف الثاني: التحكم بالصوت
    @discord.ui.button(label="رفع الصوت", style=discord.ButtonStyle.success, emoji="🔊", row=2)
    async def vol_up(self, interaction, button):
        self.player.volume = min(self.player.volume + 0.1, 2.0)
        if self.player.vc and self.player.vc.source: self.player.vc.source.volume = self.player.volume
        await self.player.update_panel()
        await interaction.response.defer()

    @discord.ui.button(label="خفض الصوت", style=discord.ButtonStyle.danger, emoji="🔉", row=2)
    async def vol_down(self, interaction, button):
        self.player.volume = max(self.player.volume - 0.1, 0.0)
        if self.player.vc and self.player.vc.source: self.player.vc.source.volume = self.player.volume
        await self.player.update_panel()
        await interaction.response.defer()

    # الصف الثالث: الأوامر الخاصة
    @discord.ui.button(label="طلب أغنية", style=discord.ButtonStyle.primary, emoji="🎵", row=3)
    async def search(self, interaction, button):
        await interaction.response.send_modal(SearchModal(self.player))

    @discord.ui.button(label="دخول غرفتي", style=discord.ButtonStyle.primary, emoji="⚡", row=3)
    async def join_me(self, interaction, button):
        if interaction.user.voice:
            channel = interaction.user.voice.channel
            if self.player.vc and self.player.vc.is_connected():
                await self.player.vc.move_to(channel)
            else:
                self.player.vc = await channel.connect()
            await interaction.response.send_message(f"✅ جئت إليك في **{channel.name}**!", ephemeral=True)
            await self.player.update_panel()
        else:
            await interaction.response.send_message("❌ يجب أن تكون في روم صوتي أولاً!", ephemeral=True)

    @discord.ui.button(label="مغادرة الروم", style=discord.ButtonStyle.danger, emoji="🚪", row=3)
    async def leave_vc(self, interaction, button):
        if self.player.vc:
            await self.player.vc.disconnect()
            self.player.vc = None
        await self.player.update_panel()
        await interaction.response.defer()

class SearchModal(discord.ui.Modal, title='🔍 بحث موسيقي ملكي'):
    q = discord.ui.TextInput(label='اسم الأغنية أو الرابط', placeholder='رابط يوتيوب أو بحث بالاسم...', required=True)
    def __init__(self, player):
        super().__init__(); self.player = player
    async def on_submit(self, interaction):
        await interaction.response.defer(ephemeral=True)
        try:
            info = await bot.loop.run_in_executor(None, lambda: yt_dlp.YoutubeDL(YDL_OPTIONS).extract_info(self.q.value, download=False))
            if 'entries' in info: info = info['entries'][0]
            song_data = {
                'url': info['url'], 'title': info['title'], 'webpage_url': info['webpage_url'],
                'thumbnail': info.get('thumbnail'), 'duration_string': str(datetime.timedelta(seconds=info.get('duration', 0))),
                'channel': interaction.user.voice.channel if interaction.user.voice else None
            }
            await self.player.queue.put(song_data)
            if not self.player.vc or not self.player.vc.is_connected():
                if interaction.user.voice: self.player.vc = await interaction.user.voice.channel.connect()
            await interaction.followup.send(f"✅ تمت إضافة **{song_data['title']}** للقائمة!", ephemeral=True)
            await self.player.update_panel()
        except Exception as e:
            await interaction.followup.send(f"⚠️ خطأ: {e}", ephemeral=True)

def get_player(guild):
    if guild.id not in players: players[guild.id] = MusicPlayer(guild)
    return players[guild.id]

@bot.event
async def on_ready():
    print(f"--- [SYSTEM ONLINE] {bot.user} ---", flush=True)
    for guild in bot.guilds:
        await get_player(guild).update_panel()
    await bot.change_presence(activity=discord.Activity(type=discord.ActivityType.listening, name="Legendary V200 👑"))

@bot.command()
async def start(ctx):
    player = get_player(ctx.guild)
    await player.update_panel()
    await ctx.message.delete()

bot.run(TOKEN)
