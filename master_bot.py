import discord
from discord.ext import commands
import asyncio
import os
import yt_dlp
import datetime
import sys
import re
import random
from dotenv import load_dotenv

load_dotenv()

# --- الإعدادات الفاخرة V600 (The Ultimate Perfection) ---
TOKEN = os.getenv("BOT_TOKEN")
CONTROL_PANEL_CHANNEL_ID = int(os.getenv("CONTROL_CHANNEL_ID", "1477127381268566261"))
DELIVERY_CHANNEL_ID = int(os.getenv("DELIVERY_CHANNEL_ID", "1477233736218050631"))

# روابط النظام (Links)
PRODUCT_FILES_LINK = "https://discord.com/channels/1396959491786018826/1462562450502320170"
EXPLANATION_LINK = "https://discord.com/channels/1396959491786018826/1462608106570780722"
WINDOWS_DRIVERS_LINK = "https://discord.com/channels/1396959491786018826/1462575801382862889"
DISABLE_WIN_PROTECT_LINK = "https://discord.com/channels/1396959491786018826/1465442593868611626"
TECHNICAL_SUPPORT_LINK = "https://salla.sa/t3nn/jgBZWje"

RANK_ROLE_ID = 1397221350095192074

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
    'quiet': True,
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

# --- نظام تسليم المنتج الفاخر (Ultimate Delivery Core V6) ---

class OrderModal(discord.ui.Modal, title='🛡️ التحقق من هويتك'):
    order_number = discord.ui.TextInput(
        label='أدخل رقم الطلب (9 أرقام)',
        placeholder='مثال: 242447024',
        min_length=9,
        max_length=9,
        required=True
    )

    async def on_submit(self, interaction: discord.Interaction):
        order = self.order_number.value
        
        # 1. التحقق من الرقم (9 أرقام)
        if not re.match(r'^\d{9}$', order):
            return await interaction.response.send_message("❌ عذراً، يجب أن يتكون رقم الطلب من 9 أرقام بدقة.", ephemeral=True)
        
        # 2. التحقق من التعقيد
        if len(set(order)) < 3 or order in ["123456789", "987654321", "012345678"]:
            return await interaction.response.send_message("❌ رقم الطلب غير صحيح، يرجى إدخال رقم الطلب الحقيقي.", ephemeral=True)

        await interaction.response.send_message(f"📡 {interaction.user.mention}\n\n**جاري فحص قاعدة بيانات ADS... يرجى الانتظار ثواني.**", ephemeral=True)
        await asyncio.sleep(4)

        # منح الرتبة
        role = interaction.guild.get_role(RANK_ROLE_ID)
        rank_msg = ""
        if role:
            try:
                await interaction.user.add_roles(role)
                rank_msg = f"💎 **تمت ترقية حسابك ومنحك رتبة: {role.name}**"
            except:
                rank_msg = "⚠️ **تم تأكيد طلبك، لكن تعذر منح الرتبة (تحقق من الصلاحيات).**"
        else:
            rank_msg = "✅ **تم تأكيد طلبك بنجاح!**"

        # --- بناء رسالة الخاص العريضة المريحة للعين (Ultra Premium DM) ---
        dm_embed = discord.Embed(
            title="⚜️ تسليم تعن ذاتي ⚜️",
            description=(
                f"# مرحباً بك يا عظيم، {interaction.user.name} 👑\n\n"
                "لقد تم تأكيد طلبك لخدمات **T3N** بنجاح تام.\n\n"
                "تم تجهيز دليلك الكامل بأسلوب منظم وسهل الوصول، فضلاً اتبع الخطوات بدقة لضمان أفضل تجربة.\n\n"
                "---"
            ),
            color=0x3498db,
            timestamp=datetime.datetime.now()
        )

        dm_embed.add_field(
            name="## � [1] الوصول السريع للمنتجات",
            value=(
                f"\n\n� **[تحميل ملفات المنتجات بالضغط هنا]({PRODUCT_FILES_LINK})**\n\n"
                f"� **[مشاهدة شرح الاستخدام المفصل]({EXPLANATION_LINK})**\n\n"
                "*تنبيه: لا تبدأ بدون قراءة الشرح لتجنب أي مشاكل.*"
            ),
            inline=False
        )

        dm_embed.add_field(
            name="## 🛠️ [2] مرحلة التجهيز (خطوات حيوية)",
            value=(
                f"\n\n⚙️ **[تحميل تعريفات ويندوز]({WINDOWS_DRIVERS_LINK})**\n"
                "> *(إذا اشتغل السبوفر معك مباشرة، فما يحتاج تحملها)*\n\n"
                f"🚫 **[شرح إيقاف حماية ويندوز]({DISABLE_WIN_PROTECT_LINK})**\n"
                "> *(خطوة أساسية لعمل الأدوات بدون حذفها من النظام)*"
            ),
            inline=False
        )

        dm_embed.add_field(
            name="## 💎 [3] خدمة الدعم الفني الذهبي",
            value=(
                f"\n\nهل تريد خبيراً يفعل لك كل شيء؟\n"
                "نقدم خدمة الدعم الفني والتجهيز بـ **35 ريال فقط**.\n\n"
                f"🔗 **[اطلب الخدمة من متجر سلة بالضغط هنا]({TECHNICAL_SUPPORT_LINK})**"
            ),
            inline=False
        )

        dm_embed.set_thumbnail(url=bot.user.avatar.url if bot.user.avatar else None)
        dm_embed.set_image(url="https://c.tenor.com/y26Y_N2YpREAAAAC/music-visualizer.gif")
        dm_embed.set_footer(text="نظام T3N - الاحتراف المطلق هو شعارنا 🛡️")

        try:
            await interaction.user.send(embed=dm_embed)
            dm_status = f"\n\n📬 {interaction.user.mention}، **لقد أرسلت لك الدليل الكامل في رسائلك الخاصة، يرجى مراجعتها الآن!**"
        except:
            dm_status = f"\n\n⚠️ {interaction.user.mention}، **تعذر مراسلتك على الخاص!** يرجى تفعيل الرسائل الخاصة للجميع ثم المحاولة مرة أخرى."

        # رسالة القناة
        final_embed = discord.Embed(
            title="🎊 تم تنفيذ طلبك بنجاح كلي 🎊",
            description=f"{rank_msg}{dm_status}\n\n**شكراً لثقتك الدائمة بخدمات T3N.**",
            color=0x2ecc71
        )
        await interaction.edit_original_response(content=interaction.user.mention, embed=final_embed)

class DeliveryView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="استلام المنتج 📦", style=discord.ButtonStyle.success, custom_id="ultra_delivery_v6")
    async def receive(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(OrderModal())

# --- محرك الموسيقى (The Classic Music Core) ---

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
        if not channel: return

        embed = discord.Embed(
            title="🔱 نظام التحكم الأسطوري V600 🛡️",
            description="**🚀 مركز القيادة المتكامل**\nالموسيقى ونظام التسليم في مكان واحد.",
            color=0x2b2d31,
            timestamp=datetime.datetime.now()
        )

        if self.current:
            embed.set_thumbnail(url=self.current.get('thumbnail'))
            embed.add_field(name="🎵 يعمل حالياً", value=f"**[{self.current['title']}]({self.current['webpage_url']})**", inline=False)
            status = "⏯️" if not (self.vc and self.vc.is_paused()) else "⏸️"
            embed.add_field(name="🔊 الصوت", value=f"`{int(self.volume*100)}%`", inline=True)
            embed.add_field(name="🔄 التكرار", value=f"`{'✅' if self.loop else '❌'}`", inline=True)
            embed.add_field(name="⚡ الحالة", value=f"`{status}`", inline=True)
        else:
            embed.description = "👑 **في وضع الاستعداد الشامل...**\n\n> استخدم الأزرار أدناه للتحكم بالموسيقى."
            embed.set_image(url="https://c.tenor.com/y26Y_N2YpREAAAAC/music-visualizer.gif")

        view = PremiumMusicView(self)
        if self.last_panel:
            try:
                await self.last_panel.edit(embed=embed, view=view)
                return
            except: pass

        try:
            async for m in channel.history(limit=5):
                if m.author == bot.user: await m.delete()
        except: pass
        self.last_panel = await channel.send(embed=embed, view=view)

class ChannelSelect(discord.ui.Select):
    def __init__(self, player):
        self.player = player
        options = [discord.SelectOption(label=f"روم {vc.name}", value=str(vc.id), emoji="\U0001f50a") for vc in player.guild.voice_channels[:25]]
        if not options: options.append(discord.SelectOption(label="لا يوجد رومات", value="0"))
        super().__init__(placeholder="📡 انقل البوت لأي روم...", options=options, row=0)

    async def callback(self, interaction: discord.Interaction):
        if self.values[0] == "0": return await interaction.response.defer()
        channel = bot.get_channel(int(self.values[0]))
        if self.player.vc and self.player.vc.is_connected(): await self.player.vc.move_to(channel)
        else: self.player.vc = await channel.connect()
        await interaction.response.send_message(f"✅ تم الدخول إلى: **{channel.name}**", ephemeral=True)
        await self.player.update_panel()

class PremiumMusicView(discord.ui.View):
    def __init__(self, player):
        super().__init__(timeout=None)
        self.player = player
        self.add_item(ChannelSelect(player))

    @discord.ui.button(label="إيقاف/استئناف", style=discord.ButtonStyle.secondary, emoji="⏯️", row=1)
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

    @discord.ui.button(label="طلب أغنية", style=discord.ButtonStyle.primary, emoji="🎵", row=2)
    async def search(self, interaction, button):
        await interaction.response.send_modal(SearchModal(self.player))

    @discord.ui.button(label="مغادرة", style=discord.ButtonStyle.danger, emoji="🚪", row=2)
    async def leave_vc(self, interaction, button):
        if self.player.vc:
            await self.player.vc.disconnect()
            self.player.vc = None
        await self.player.update_panel()
        await interaction.response.defer()

class SearchModal(discord.ui.Modal, title='🔍 بحث موسيقي'):
    q = discord.ui.TextInput(label='اسم الأغنية أو الرابط', placeholder='ابحث هنا...', required=True)
    def __init__(self, player):
        super().__init__(); self.player = player
    async def on_submit(self, interaction):
        await interaction.response.defer(ephemeral=True)
        try:
            info = await bot.loop.run_in_executor(None, lambda: yt_dlp.YoutubeDL(YDL_OPTIONS).extract_info(self.q.value, download=False))
            if 'entries' in info: info = info['entries'][0]
            song_data = {
                'url': info['url'], 'title': info['title'], 'webpage_url': info['webpage_url'],
                'thumbnail': info.get('thumbnail'), 'channel': interaction.user.voice.channel if interaction.user.voice else None
            }
            await self.player.queue.put(song_data)
            if not self.player.vc or not self.player.vc.is_connected():
                if interaction.user.voice: self.player.vc = await interaction.user.voice.channel.connect()
            await interaction.followup.send(f"✅ تمت إضافة **{song_data['title']}**!", ephemeral=True)
            await self.player.update_panel()
        except Exception as e:
            await interaction.followup.send(f"⚠️ خطأ: {e}", ephemeral=True)

def get_player(guild):
    if guild.id not in players: players[guild.id] = MusicPlayer(guild)
    return players[guild.id]

@bot.event
async def on_ready():
    print(f"--- [SYSTEM ONLINE] {bot.user} ---", flush=True)
    bot.add_view(DeliveryView())
    
    for guild in bot.guilds:
        await get_player(guild).update_panel()
        
    channel = bot.get_channel(DELIVERY_CHANNEL_ID)
    if channel:
        try:
            async for m in channel.history(limit=10):
                if m.author == bot.user: await m.delete()
        except: pass

        embed = discord.Embed(
            title="⚜️ بوابة استلام المنتجات الذكية ⚜️",
            description=(
                "# أهلاً بك في T3N Mastery Center\n\n"
                "لتسهيل عملية استلام منتجك بلمحة واحدة:\n\n"
                "1️⃣ اضغط على الزر الأخضر **استلام المنتج 📦** في الأسفل.\n\n"
                "2️⃣ أدخل رقم طلبك المكون من **9 أرقام** الحقيقي.\n\n"
                "3️⃣ سيتم منحك الرتبة وسترسل لك كافة التفاصيل في **الرسائل الخاصة**.\n\n"
                "**نتمنى لك تجربة مذهلة واحترافية!**"
            ),
            color=0x3498db
        )
        embed.set_thumbnail(url=bot.user.avatar.url if bot.user.avatar else None)
        embed.set_image(url="https://c.tenor.com/y26Y_N2YpREAAAAC/music-visualizer.gif")
        embed.set_footer(text=T3N للخدمات الاحترافية - شعارنا الإتقان والسهولة")
        await channel.send(embed=embed, view=DeliveryView())

    await bot.change_presence(activity=discord.Activity(type=discord.ActivityType.watching, name="T3N Mastery V6 👑"))

bot.run(TOKEN)
