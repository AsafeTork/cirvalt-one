package org.cirvalt.core

import android.app.Activity
import android.graphics.Color
import android.graphics.Typeface
import android.graphics.drawable.GradientDrawable
import android.os.Bundle
import android.text.InputType
import android.view.Gravity
import android.view.View
import android.widget.Button
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.Switch
import android.widget.TextView
import android.widget.Toast

/** Local UI prototype only. Approval and connection actions are deliberately not wired to a backend. */
class AdminActivity : Activity() {
    private val navy = Color.rgb(16, 39, 70)
    private val blue = Color.rgb(35, 89, 181)
    private val ink = Color.rgb(28, 43, 60)
    private val muted = Color.rgb(91, 108, 128)
    private val line = Color.rgb(221, 229, 237)
    private val canvas = Color.rgb(245, 247, 250)
    private val white = Color.WHITE
    private val pad get() = (resources.displayMetrics.density * 16).toInt()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.statusBarColor = navy
        window.navigationBarColor = navy

        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setBackgroundColor(canvas)
        }
        val header = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
            setPadding(pad, pad / 2, pad, pad / 2)
            setBackgroundColor(navy)
        }
        val brand = column().apply {
            addView(text("CIRVALT ONE", 18f, white, true))
            addView(text("ADMINISTRAÇÃO · P01", 10f, Color.rgb(199, 213, 229), true))
        }
        header.addView(brand, LinearLayout.LayoutParams(0, -2, 1f))
        header.addView(text("DEMO", 11f, white, true).apply {
            setPadding(pad / 2, pad / 3, pad / 2, pad / 3)
            background = rounded(blue, 6)
        })
        root.addView(header)

        val nav = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            setPadding(pad / 2, pad / 2, pad / 2, pad / 2)
            setBackgroundColor(white)
        }
        val scroll = ScrollView(this)
        val content = column().apply { setPadding(pad, pad, pad, pad) }
        val approvals = column()
        val integrations = column()
        val usersButton = button("Aprovações", true)
        val integrationsButton = button("Conexões", false)
        nav.addView(usersButton, LinearLayout.LayoutParams(0, -2, 1f).apply { marginEnd = pad / 2 })
        nav.addView(integrationsButton, LinearLayout.LayoutParams(0, -2, 1f))
        root.addView(nav)
        root.addView(scroll, LinearLayout.LayoutParams(-1, 0, 1f))
        setContentView(root)

        val notice = card()
        notice.addView(text("PRÉVIA DE INTERFACE · SEM BACKEND", 11f, blue, true))
        notice.addView(text("Não há cadastros reais nem conexão com notebook ou broker neste APK. Os botões abaixo só demonstram o fluxo no próprio aparelho.", 13f, ink))
        content.addView(notice)

        approvals.addView(text("Aprovação de usuários", 23f, navy, true))
        approvals.addView(text("Revise o pedido e confirme a identidade antes de habilitar uma conta.", 14f, muted))
        val sample = card()
        sample.addView(text("EXEMPLO ILUSTRATIVO · NÃO É UMA CONTA REAL", 10f, muted, true))
        sample.addView(text("Conta de demonstração", 17f, navy, true))
        sample.addView(text("Solicitação simulada · sem nome, documento ou contato pessoal", 13f, muted))
        val state = text("Aguardando revisão (demonstração)", 12f, blue, true).apply { setPadding(0, pad / 2, 0, pad / 2) }
        sample.addView(state)
        val actions = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        val approve = button("Aprovar", true)
        val reject = button("Negar", false)
        actions.addView(approve, LinearLayout.LayoutParams(0, -2, 1f).apply { marginEnd = pad / 2 })
        actions.addView(reject, LinearLayout.LayoutParams(0, -2, 1f))
        sample.addView(actions)
        approve.setOnClickListener { state.text = "Ação simulada · nenhuma conta foi alterada"; Toast.makeText(this, "Demonstração: aprovação não enviada", Toast.LENGTH_SHORT).show() }
        reject.setOnClickListener { state.text = "Ação simulada · nenhuma conta foi alterada"; Toast.makeText(this, "Demonstração: recusa não enviada", Toast.LENGTH_SHORT).show() }
        approvals.addView(sample)
        approvals.addView(text("Na integração real, aprovação deve passar pelo servidor e manter trilha de auditoria. Não liberar estação só por cadastro aprovado.", 13f, muted))

        integrations.addView(text("Conexões do ONE", 23f, navy, true))
        integrations.addView(text("Campos de referência. Este APK não testa nem grava conexões.", 14f, muted))

        val notebook = card()
        notebook.addView(text("Notebook · CORE", 17f, navy, true))
        notebook.addView(text("A IA e a política permanecem no notebook. Token não deve ir para logs nem ser compartilhado.", 13f, muted))
        notebook.addView(field("Endereço local", "http://IP_DO_NOTEBOOK", InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_VARIATION_URI))
        notebook.addView(field("Porta da API", "8765", InputType.TYPE_CLASS_NUMBER))
        notebook.addView(field("Token local", "Informado fora do demo", InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_VARIATION_PASSWORD))
        notebook.addView(button("Testar notebook · demo", true).apply { setOnClickListener { toastNoConnection() } })
        integrations.addView(notebook)

        val broker = card()
        broker.addView(text("ESP32 · broker MQTT", 17f, navy, true))
        broker.addView(text("O ESP32 informa estado e telemetria; a imagem da câmera não trafega por MQTT.", 13f, muted))
        broker.addView(field("Broker", "broker.local", InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_VARIATION_URI))
        broker.addView(field("Porta", "1883 (mqtt) · 8883 (mqtts)", InputType.TYPE_CLASS_NUMBER))
        broker.addView(field("ID da estação", "one-p01", InputType.TYPE_CLASS_TEXT))
        broker.addView(field("Usuário", "Credencial por estação", InputType.TYPE_CLASS_TEXT))
        broker.addView(field("Senha", "Não incluída no APK", InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_VARIATION_PASSWORD))
        broker.addView(Switch(this).apply { text = "TLS / MQTT seguro (quando configurado)"; setTextColor(ink); isChecked = false })
        broker.addView(text("Tópicos: cirvalt/v1/{station}/availability · telemetry · presence · event · ack", 12f, muted))
        broker.addView(text("Disponibilidade retida/QoS 1 · telemetria QoS 0 · eventos e ACK QoS 1", 12f, muted))
        broker.addView(button("Testar broker · demo", true).apply { setOnClickListener { toastNoConnection() } })
        integrations.addView(broker)

        usersButton.setOnClickListener {
            content.removeAllViews(); content.addView(notice); content.addView(approvals)
            usersButton.background = rounded(blue, 6); usersButton.setTextColor(white)
            integrationsButton.background = rounded(white, 6); integrationsButton.setTextColor(navy)
            scroll.scrollTo(0, 0)
        }
        integrationsButton.setOnClickListener {
            content.removeAllViews(); content.addView(notice); content.addView(integrations)
            integrationsButton.background = rounded(blue, 6); integrationsButton.setTextColor(white)
            usersButton.background = rounded(white, 6); usersButton.setTextColor(navy)
            scroll.scrollTo(0, 0)
        }
        content.addView(approvals)
        scroll.addView(content)
    }

    private fun toastNoConnection() = Toast.makeText(this, "Prévia: nenhum serviço foi contatado", Toast.LENGTH_SHORT).show()

    private fun column() = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }

    private fun card() = column().apply {
        setPadding(pad, pad, pad, pad)
        background = GradientDrawable().apply {
            setColor(white)
            cornerRadius = (resources.displayMetrics.density * 6).toFloat()
            setStroke((resources.displayMetrics.density).toInt().coerceAtLeast(1), line)
        }
        layoutParams = LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = pad }
    }

    private fun text(value: String, size: Float, color: Int, bold: Boolean = false) = TextView(this).apply {
        text = value; textSize = size; setTextColor(color)
        if (bold) typeface = Typeface.create("sans-serif", Typeface.BOLD)
        setPadding(0, 0, 0, pad / 3)
    }

    private fun button(value: String, primary: Boolean) = Button(this).apply {
        text = value; isAllCaps = false; textSize = 13f
        setTextColor(if (primary) white else navy)
        background = rounded(if (primary) blue else canvas, 6)
        minHeight = (resources.displayMetrics.density * 48).toInt()
    }

    private fun rounded(color: Int, radius: Int) = GradientDrawable().apply {
        setColor(color); cornerRadius = (resources.displayMetrics.density * radius).toFloat()
    }

    private fun field(label: String, hint: String, input: Int) = column().apply {
        addView(text(label, 12f, muted, true))
        addView(EditText(this@AdminActivity).apply {
            this.hint = hint
            inputType = input
            textSize = 14f
            setSingleLine(true)
            setTextColor(ink)
            setHintTextColor(muted)
            setPadding(pad / 2, 0, pad / 2, 0)
            background = GradientDrawable().apply {
                setColor(canvas); cornerRadius = (resources.displayMetrics.density * 6).toFloat()
                setStroke((resources.displayMetrics.density).toInt().coerceAtLeast(1), line)
            }
        }, LinearLayout.LayoutParams(-1, (resources.displayMetrics.density * 48).toInt()).apply { bottomMargin = pad / 2 })
        layoutParams = LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = pad / 2 }
    }
}
