import discord
from discord.ext import commands
import re

# --- الإعدادات (Bot Configuration) ---
TOKEN = "MTQyMTkyMDYxNjM4MjIwNTk2Mg.GSLwWk.pBx7Abp_bUuzO5T5K4O20cf62H_GQqBQx0B9dA"
DELIVERY_CHANNEL_ID = 1477233736218050631  # الغرفة التي سيتم فيها وضع الرسالة
PRODUCT_ROLE_ID = 1462203173006479361      # أيدي الرتبة التي سيتم منحها (يجب تحديثها إذا كانت مختلفة)

# روابط المنتجات
PRODUCT_FILES_LINK = "https://discord.com/channels/1396959491786018826/1462562450502320170"
EXPLANATION_LINK = "https://discord.com/channels/1396959491786018826/1462608106570780722"

intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)

# --- نظام تسليم المنتج الفاخر (Premium Delivery System) ---

class OrderModal(discord.ui.Modal, title='📦 تاكيد طلب المنتج'):
    order_number = discord.ui.TextInput(
        label='رقم الطلب (9 أرقام)',
        placeholder='مثال: 242447024',
        min_length=9,
        max_length=9,
        required=True
    )

    async def on_submit(self, interaction: discord.Interaction):
        # التحقق من أن رقم الطلب مكون من 9 أرقام
        if not re.match(r'^\d{9}$', self.order_number.value):
            return await interaction.response.send_message("❌ رقم الطلب غير صحيح، يجب أن يتكون من 9 أرقام بدقة.", ephemeral=True)

        # منح الرتبة للمستخدم
        role = interaction.guild.get_role(PRODUCT_ROLE_ID)
        if role:
            try:
                await interaction.user.add_roles(role)
                rank_status = f"✅ تم منحك رتبة: **{role.name}**"
            except discord.Forbidden:
                rank_status = "⚠️ لم أتمكن من منحك الرتبة (تأكد من صلاحيات البوت)."
        else:
            rank_status = "⚠️ لم يتم العثور على الرتبة المحددة (يجب ضبط PRODUCT_ROLE_ID)."

        # بناء الرسالة التأكيدية
        embed = discord.Embed(
            title="✅ تم تأكيد الطلب بنجاح",
            description=f"مرحباً بك {interaction.user.mention}، تم تأكيد طلبك بنجاح.\n\n{rank_status}",
            color=0x2ecc71
        )
        embed.add_field(name="📂 ملفات المنتجات", value=f"[اضغط هنا للوصول للملفات]({PRODUCT_FILES_LINK})", inline=False)
        embed.add_field(name="📖 شرح الاستخدام", value=f"[اضغط هنا لمشاهدة الشرح]({EXPLANATION_LINK})", inline=False)
        embed.set_footer(text="نظام تسليم المنتجات الآلي - ADS")
        
        await interaction.response.send_message(embed=embed, ephemeral=True)

class DeliveryView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="استلام المنتج 📦", style=discord.ButtonStyle.success, custom_id="receive_product_btn")
    async def receive_product(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(OrderModal())

@bot.event
async def on_ready():
    print(f"--- [DELIVERY SYSTEM ONLINE] {bot.user} ---", flush=True)
    # إضافة الـ View لمعالجة الأزرار حتى بعد إعادة تشغيل البوت
    bot.add_view(DeliveryView())
    
    # محاولة إرسال الرسالة في القناة المخصصة إذا لم تكن موجودة
    channel = bot.get_channel(DELIVERY_CHANNEL_ID)
    if channel:
        # مسح الرسائل القديمة للبوت لتجنب التكرار
        try:
            async for message in channel.history(limit=5):
                if message.author == bot.user:
                    await message.delete()
        except:
            pass

        embed = discord.Embed(
            title="⚜️ نظام تسليم المنتجات ⚜️",
            description=(
                "أهلاً بك في مركز استلام المنتجات.\n\n"
                "> لإكمال عملية الاستلام، يرجى الضغط على الزر أدناه وإدخال رقم الطلب الخاص بك والمكون من **9 أرقام**.\n\n"
                "**ملاحظة:** ستحصل على رصيدك من الروابط والشروحات فوراً بعد التأكيد."
            ),
            color=0x3498db
        )
        embed.set_thumbnail(url=bot.user.avatar.url if bot.user.avatar else None)
        embed.set_image(url="https://c.tenor.com/y26Y_N2YpREAAAAC/music-visualizer.gif") # أو أي صورة جمالية أخرى
        embed.set_footer(text="شركة ADS للخدمات المتكاملة")
        
        await channel.send(embed=embed, view=DeliveryView())

@bot.command()
async def setup_delivery(ctx):
    """أمر يدوي لضبط نظام التسليم"""
    if not ctx.author.guild_permissions.administrator:
        return await ctx.send("❌ هذا الأمر للمسؤولين فقط.")
    
    embed = discord.Embed(
        title="⚜️ نظام تسليم المنتجات ⚜️",
        description=(
            "أهلاً بك في مركز استلام المنتجات.\n\n"
            "> لإكمال عملية الاستلام، يرجى الضغط على الزر أدناه وإدخال رقم الطلب الخاص بك والمكون من **9 أرقام**.\n\n"
            "**ملاحظة:** ستحصل على رصيدك من الروابط والشروحات فوراً بعد التأكيد."
        ),
        color=0x3498db
    )
    await ctx.send(embed=embed, view=DeliveryView())

bot.run(TOKEN)
