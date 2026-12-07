// CIRVALT MODULE
// ID: CV-P01-NETWORK-e7ad4af7-efcf-43c5-bb7b-aac81949565a
// DOMAIN: NETWORK
// PURPOSE: android/app/src/main/java/org/cirvalt/core/AdminActivity.kt
// CIRVALT MODULE: CV-NETWORK-SECTION-2430b090-079a-415e-9f76-da1418d01f92 | Responsabilidade: android/app/src/main/java/org/cirvalt/core/AdminActivity.kt. Mantenha esta lógica neste módulo e conecte outros domínios por contratos explícitos.
package org.cirvalt.core

import android.app.Activity
import android.graphics.Color
import android.graphics.Typeface
import android.graphics.drawable.GradientDrawable
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.security.keystore.KeyGenParameterSpec
import android.security.keystore.KeyProperties
import android.text.InputType
import android.util.Base64
import android.view.Gravity
import android.view.View
import android.widget.Button
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.Switch
import android.widget.TextView
import android.widget.Toast
import okhttp3.Call
import okhttp3.Callback
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.Response
import org.eclipse.paho.client.mqttv3.IMqttActionListener
import org.eclipse.paho.client.mqttv3.IMqttDeliveryToken
import org.eclipse.paho.client.mqttv3.IMqttToken
import org.eclipse.paho.client.mqttv3.MqttAsyncClient
import org.eclipse.paho.client.mqttv3.MqttCallbackExtended
import org.eclipse.paho.client.mqttv3.MqttConnectOptions
import org.eclipse.paho.client.mqttv3.MqttException
import org.eclipse.paho.client.mqttv3.MqttMessage
import org.eclipse.paho.client.mqttv3.persist.MemoryPersistence
import org.json.JSONObject
import java.nio.charset.StandardCharsets
import java.security.KeyStore
import java.util.UUID
import java.util.concurrent.TimeUnit
import javax.crypto.Cipher
import javax.crypto.KeyGenerator
import javax.crypto.SecretKey
import javax.crypto.spec.GCMParameterSpec

/** Admin preview with an active MQTT monitor and a connectivity check for the local CORE server. */
class AdminActivity : Activity() {
    private val navy = Color.rgb(16, 39, 70)
    private val blue = Color.rgb(35, 89, 181)
    private val ink = Color.rgb(28, 43, 60)
    private val muted = Color.rgb(91, 108, 128)
    private val line = Color.rgb(221, 229, 237)
    private val canvas = Color.rgb(245, 247, 250)
    private val white = Color.WHITE
    private val pad get() = (resources.displayMetrics.density * 16).toInt()
    private val prefs by lazy { getSharedPreferences("cirvalt_admin_config", MODE_PRIVATE) }
    private val fields = mutableMapOf<String, EditText>()
    private val handler = Handler(Looper.getMainLooper())
    private val http by lazy {
        OkHttpClient.Builder().connectTimeout(6, TimeUnit.SECONDS)
            .readTimeout(6, TimeUnit.SECONDS).build()
    }
    private var mqttClient: MqttAsyncClient? = null
    private var tlsSwitch: Switch? = null
    private var mqttStatus: TextView? = null
    private var notebookStatus: TextView? = null
    private var messageView: TextView? = null
    private var receivedCountView: TextView? = null
    private var confirmedCountView: TextView? = null
    private var collectedMassView: TextView? = null
    private var massReadingView: TextView? = null
    private var pollutionView: TextView? = null
    private var localityView: TextView? = null
    private val recentMessages = mutableListOf<String>()
    private val confirmedEventIds = mutableSetOf<String>()
    private var receivedMessages = 0
    private var confirmedDeposits = 0
    private var currentMassGrams: Double? = null
    private var collectedMassGrams = 0.0
    private var currentPollution = "Não disponível · sensor não conectado"
    private var currentStationState = "aguardando"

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
        header.addView(text("PREVIEW", 10f, white, true).apply {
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
        val monitor = column()
        val integrations = column()
        val monitorButton = button("Monitoramento", true)
        val integrationsButton = button("Conexões", false)
        nav.addView(monitorButton, LinearLayout.LayoutParams(0, -2, 1f).apply { marginEnd = pad / 2 })
        nav.addView(integrationsButton, LinearLayout.LayoutParams(0, -2, 1f))
        root.addView(nav)
        root.addView(scroll, LinearLayout.LayoutParams(-1, 0, 1f))
        setContentView(root)

        val notice = card()
        notice.addView(text("SAÚDE DO SISTEMA · DADOS RECEBIDOS", 11f, blue, true))
        notice.addView(text("Este app monitora conexões e telemetria; não aprova usuários. Só sensores conectados produzem métricas de massa ou poluição.", 13f, ink))
        content.addView(notice)

        monitor.addView(text("Painel operacional", 23f, navy, true))
        monitor.addView(text("Saúde do broker, notebook e estação; os números abaixo mudam somente quando mensagens reais chegam.", 14f, muted))
        val health = card()
        health.addView(text("ESTAÇÃO / LOCALIDADE", 10f, muted, true))
        localityView = text("Localidade não configurada · estação aguardando", 16f, navy, true)
        health.addView(localityView)
        monitor.addView(health)
        val metrics = card()
        metrics.addView(text("MÉTRICAS RECEBIDAS", 10f, muted, true))
        receivedCountView = metricRow(metrics, "Mensagens MQTT", "0")
        confirmedCountView = metricRow(metrics, "Depósitos confirmados", "0")
        collectedMassView = metricRow(metrics, "Massa confirmada coletada", "0 g · sem ACK")
        massReadingView = metricRow(metrics, "Leitura atual da balança", "Não disponível")
        pollutionView = metricRow(metrics, "Poluição do ar", "Não disponível · sensor não conectado")
        metrics.addView(text("Massa é uma leitura instantânea; só ACK explícito de depósito conta como coleta. Sem sensor ambiental, poluição permanece indisponível.", 11f, muted))
        monitor.addView(metrics)
        val live = card()
        live.addView(text("ÚLTIMAS MENSAGENS DA ESTAÇÃO", 10f, muted, true))
        messageView = text("Sem telemetria recebida.", 12f, ink).apply {
            setPadding(pad / 2, pad / 2, pad / 2, pad / 2)
            background = rounded(canvas, 6)
        }
        live.addView(messageView)
        monitor.addView(live)

        integrations.addView(text("Conexões do ONE", 23f, navy, true))
        integrations.addView(text("Configurações do monitor Admin. O app da câmera mantém seus próprios perfis de sistema, separados desta conexão.", 14f, muted))

        val notebook = card()
        notebook.addView(text("Notebook · servidor CORE", 17f, navy, true))
        notebook.addView(text("O teste verifica /api/state com o token local. O endereço deve ser acessível pela rede atual; use HTTPS fora da LAN.", 13f, muted))
        notebook.addView(field("notebookUrl", "URL base do notebook", "http://192.168.1.10:8765", InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_VARIATION_URI))
        notebook.addView(field("notebookToken", "Token local", "Token configurado no servidor", InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_VARIATION_PASSWORD, secret = true))
        notebookStatus = text("Notebook: não testado", 12f, muted, true)
        notebook.addView(notebookStatus)
        notebook.addView(button("Testar notebook", true).apply { setOnClickListener { testNotebook() } })
        integrations.addView(notebook)

        val broker = card()
        broker.addView(text("ESP32 · broker MQTT", 17f, navy, true))
        broker.addView(text("A conexão é somente de leitura neste APK: availability, telemetry, presence, event e ack. Imagens não passam por MQTT.", 13f, muted))
        broker.addView(field("mqttHost", "Host do broker", "broker.local", InputType.TYPE_CLASS_TEXT))
        broker.addView(field("mqttPort", "Porta", "8883 (TLS) ou 1883 (LAN)", InputType.TYPE_CLASS_NUMBER))
        broker.addView(field("stationId", "ID da estação", "one-p01", InputType.TYPE_CLASS_TEXT))
        broker.addView(field("localityName", "Localidade", "Bragança · ponto de coleta", InputType.TYPE_CLASS_TEXT))
        broker.addView(field("mqttUser", "Usuário", "Credencial por estação", InputType.TYPE_CLASS_TEXT))
        broker.addView(field("mqttPassword", "Senha", "Senha do broker", InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_VARIATION_PASSWORD, secret = true))
        tlsSwitch = Switch(this).apply {
            text = "TLS / MQTTS (recomendado)"
            setTextColor(ink)
            isChecked = prefs.getBoolean("mqttTls", true)
            setPadding(0, pad / 3, 0, pad / 3)
            setOnCheckedChangeListener { _, enabled -> prefs.edit().putBoolean("mqttTls", enabled).apply() }
        }
        broker.addView(tlsSwitch)
        broker.addView(text("Inscrição: cirvalt/v1/{station}/# · QoS 1 · mensagens limitadas a 4 KiB · sem publicação de comandos.", 12f, muted))
        mqttStatus = text("Broker: desconectado", 12f, muted, true).apply { setPadding(0, pad / 2, 0, pad / 4) }
        broker.addView(mqttStatus)
        broker.addView(button("Conectar ao broker", true).apply { setOnClickListener { connectBroker() } })
        broker.addView(button("Desconectar", false).apply { setOnClickListener { disconnectBroker("Desconectado pelo operador") } })
        broker.addView(text("O notebook CORE deve assinar os mesmos tópicos e encaminhar telemetria ao serviço remoto configurado. Este APK não aciona servo nem decide rotas.", 12f, muted))
        integrations.addView(broker)

        monitorButton.setOnClickListener {
            content.removeAllViews(); content.addView(notice); content.addView(monitor)
            monitorButton.background = rounded(blue, 6); monitorButton.setTextColor(white)
            integrationsButton.background = rounded(white, 6); integrationsButton.setTextColor(navy)
            scroll.scrollTo(0, 0)
        }
        integrationsButton.setOnClickListener {
            content.removeAllViews(); content.addView(notice); content.addView(integrations)
            integrationsButton.background = rounded(blue, 6); integrationsButton.setTextColor(white)
            monitorButton.background = rounded(white, 6); monitorButton.setTextColor(navy)
            scroll.scrollTo(0, 0)
        }
        content.addView(monitor)
        scroll.addView(content)
    }

    private fun connectBroker() {
        val host = fields["mqttHost"]?.text?.toString()?.trim()?.removePrefix("mqtts://")?.removePrefix("mqtt://").orEmpty()
        val port = fields["mqttPort"]?.text?.toString()?.trim()?.toIntOrNull()
        val station = fields["stationId"]?.text?.toString()?.trim().orEmpty()
        if (host.isBlank() || host.any { it.isWhitespace() } || port !in 1..65535 || !station.matches(Regex("[A-Za-z0-9_-]{1,32}"))) {
            toast("Confira host, porta e ID da estação")
            return
        }
        saveConfiguration()
        disconnectBroker("Reconectando…", showToast = false)
        val tls = tlsSwitch?.isChecked == true
        val uri = "${if (tls) "ssl" else "tcp"}://$host:$port"
        val client = try {
            MqttAsyncClient(uri, "onea-${UUID.randomUUID().toString().take(8)}", MemoryPersistence())
        } catch (e: Exception) {
            setMqttStatus("Broker: configuração inválida")
            toast("Não foi possível criar o cliente MQTT")
            return
        }
        mqttClient = client
        client.setCallback(object : MqttCallbackExtended {
            override fun connectComplete(reconnect: Boolean, serverURI: String) {
                setMqttStatus("Broker: conectado${if (reconnect) " novamente" else ""} · $serverURI")
                try {
                    client.subscribe("cirvalt/v1/$station/#", 1)
                } catch (e: MqttException) {
                    setMqttStatus("Broker conectado; falha ao assinar tópicos")
                }
            }

            override fun connectionLost(cause: Throwable?) {
                setMqttStatus("Broker: conexão perdida · reconectando")
            }

            override fun messageArrived(topic: String, message: MqttMessage) {
                val bytes = message.payload ?: return
                if (bytes.size > 4096 || !topic.startsWith("cirvalt/v1/$station/")) return
                val rawPayload = String(bytes, StandardCharsets.UTF_8)
                val payload = rawPayload.replace("\n", " ").take(420)
                val data = try { JSONObject(rawPayload) } catch (_: Exception) { JSONObject() }
                val kind = topic.substringAfterLast('/')
                val scale = data.optDouble("scale_g", Double.NaN)
                val depositedMass = data.optDouble("mass_g", Double.NaN)
                val pm25 = data.optDouble("pm25_ug_m3", Double.NaN)
                val depositConfirmed = data.optBoolean("deposit_confirmed", false)
                val eventId = data.optString("event_id", "")
                val newDeposit = kind == "ack" && depositConfirmed && eventId.isNotBlank() && synchronized(confirmedEventIds) { confirmedEventIds.add(eventId) }
                val entry = "${topic.substringAfterLast('/')} · ${System.currentTimeMillis()}\n$payload"
                handler.post {
                    receivedMessages++
                    if (scale.isFinite()) currentMassGrams = scale
                    if (pm25.isFinite()) currentPollution = "PM2.5 · ${"%.1f".format(pm25)} µg/m³"
                    currentStationState = if (kind == "availability") data.optString("state", "mensagem recebida") else "online · $kind"
                    if (newDeposit) {
                        confirmedDeposits++
                        if (depositedMass.isFinite() && depositedMass > 0) collectedMassGrams += depositedMass
                    }
                    val locality = fields["localityName"]?.text?.toString()?.trim().orEmpty().ifBlank { "Localidade não informada" }
                    localityView?.text = "$locality · $station · $currentStationState"
                    receivedCountView?.text = receivedMessages.toString()
                    confirmedCountView?.text = confirmedDeposits.toString()
                    collectedMassView?.text = "${"%.0f".format(collectedMassGrams)} g · soma de ACKs explícitos"
                    massReadingView?.text = currentMassGrams?.let { "${"%.0f".format(it)} g · leitura atual" } ?: "Não disponível · sem scale_g"
                    pollutionView?.text = currentPollution
                    recentMessages.add(0, entry)
                    while (recentMessages.size > 8) recentMessages.removeAt(recentMessages.lastIndex)
                    messageView?.text = recentMessages.joinToString("\n\n")
                }
            }

            override fun deliveryComplete(token: IMqttDeliveryToken?) = Unit
        })
        setMqttStatus("Broker: conectando em $host:$port…")
        val options = MqttConnectOptions().apply {
            isAutomaticReconnect = true
            isCleanSession = true
            connectionTimeout = 10
            keepAliveInterval = 30
            fields["mqttUser"]?.text?.toString()?.trim()?.takeIf { it.isNotEmpty() }?.let { userName = it }
            secret("mqttPassword").takeIf { it.isNotEmpty() }?.let { password = it.toCharArray() }
        }
        client.connect(options, null, object : IMqttActionListener {
            override fun onSuccess(asyncActionToken: IMqttToken?) {
                setMqttStatus("Broker conectado · assinando tópicos da estação $station")
            }

            override fun onFailure(asyncActionToken: IMqttToken?, exception: Throwable?) {
                setMqttStatus("Broker: falha na conexão · confira host, porta, TLS e credenciais")
                try { client.close() } catch (_: Exception) { }
                toast("Falha ao conectar ao broker MQTT")
            }
        })
    }

    private fun testNotebook() {
        saveConfiguration()
        val base = fields["notebookUrl"]?.text?.toString()?.trim()?.trimEnd('/').orEmpty()
        val token = secret("notebookToken")
        if (!(base.startsWith("http://") || base.startsWith("https://")) || token.length < 24) {
            notebookStatus?.text = "Notebook: informe URL e token válido (mín. 24 caracteres)"
            return
        }
        notebookStatus?.text = "Notebook: testando…"
        val request = Request.Builder().url("$base/api/state")
            .header("Authorization", "Bearer $token").get().build()
        http.newCall(request).enqueue(object : Callback {
            override fun onFailure(call: Call, e: java.io.IOException) {
                handler.post { notebookStatus?.text = "Notebook: indisponível nesta rede" }
            }

            override fun onResponse(call: Call, response: Response) {
                val ok = response.isSuccessful
                response.close()
                handler.post {
                    notebookStatus?.text = if (ok) "Notebook: API autenticada e acessível" else "Notebook: HTTP ${response.code} · confira token e servidor"
                }
            }
        })
    }

    private fun saveConfiguration() {
        prefs.edit()
            .putString("notebookUrl", fields["notebookUrl"]?.text?.toString()?.trim())
            .putString("mqttHost", fields["mqttHost"]?.text?.toString()?.trim())
            .putString("mqttPort", fields["mqttPort"]?.text?.toString()?.trim())
            .putString("stationId", fields["stationId"]?.text?.toString()?.trim())
            .putString("localityName", fields["localityName"]?.text?.toString()?.trim())
            .putString("mqttUser", fields["mqttUser"]?.text?.toString()?.trim())
            .putBoolean("mqttTls", tlsSwitch?.isChecked == true)
            .apply()
        storeSecret("notebookToken", fields["notebookToken"]?.text?.toString().orEmpty())
        storeSecret("mqttPassword", fields["mqttPassword"]?.text?.toString().orEmpty())
    }

    private fun disconnectBroker(message: String, showToast: Boolean = true) {
        val client = mqttClient
        mqttClient = null
        if (client != null) {
            try {
                if (client.isConnected) client.disconnect()
                client.close()
            } catch (_: Exception) { }
        }
        setMqttStatus(message)
        if (showToast) toast(message)
    }

    private fun setMqttStatus(value: String) = handler.post { mqttStatus?.text = value }

    private fun toast(value: String) = handler.post { Toast.makeText(this, value, Toast.LENGTH_SHORT).show() }

    private fun secret(name: String): String {
        val encrypted = prefs.getString("secret_$name", null) ?: return ""
        return try {
            val bytes = Base64.decode(encrypted, Base64.NO_WRAP)
            if (bytes.size <= 12) return ""
            val cipher = Cipher.getInstance("AES/GCM/NoPadding")
            cipher.init(Cipher.DECRYPT_MODE, keystoreKey(), GCMParameterSpec(128, bytes.copyOfRange(0, 12)))
            String(cipher.doFinal(bytes.copyOfRange(12, bytes.size)), StandardCharsets.UTF_8)
        } catch (_: Exception) { "" }
    }

    private fun storeSecret(name: String, value: String) {
        if (value.isEmpty()) {
            prefs.edit().remove("secret_$name").apply()
            return
        }
        try {
            val cipher = Cipher.getInstance("AES/GCM/NoPadding")
            cipher.init(Cipher.ENCRYPT_MODE, keystoreKey())
            val encrypted = cipher.iv + cipher.doFinal(value.toByteArray(StandardCharsets.UTF_8))
            prefs.edit().putString("secret_$name", Base64.encodeToString(encrypted, Base64.NO_WRAP)).apply()
        } catch (_: Exception) {
            toast("Não foi possível proteger a credencial neste aparelho")
        }
    }

    private fun keystoreKey(): SecretKey {
        val alias = "cirvalt-one-admin-config"
        val store = KeyStore.getInstance("AndroidKeyStore").apply { load(null) }
        (store.getKey(alias, null) as? SecretKey)?.let { return it }
        val generator = KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES, "AndroidKeyStore")
        generator.init(KeyGenParameterSpec.Builder(alias, KeyProperties.PURPOSE_ENCRYPT or KeyProperties.PURPOSE_DECRYPT)
            .setBlockModes(KeyProperties.BLOCK_MODE_GCM)
            .setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE)
            .setRandomizedEncryptionRequired(true)
            .build())
        return generator.generateKey()
    }

    override fun onDestroy() {
        disconnectBroker("Desconectado ao fechar o app", showToast = false)
        http.dispatcher.cancelAll()
        super.onDestroy()
    }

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

    private fun metricRow(parent: LinearLayout, label: String, initial: String): TextView {
        val row = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
            setPadding(0, pad / 3, 0, pad / 3)
        }
        row.addView(text(label, 13f, muted), LinearLayout.LayoutParams(0, -2, 1f))
        val value = text(initial, 14f, navy, true).apply { gravity = Gravity.END }
        row.addView(value)
        parent.addView(row)
        return value
    }

    private fun field(key: String, label: String, hint: String, input: Int, secret: Boolean = false) = column().apply {
        addView(text(label, 12f, muted, true))
        val editor = EditText(this@AdminActivity).apply {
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
            val saved = if (secret) this@AdminActivity.secret(key) else prefs.getString(key, null).orEmpty()
            if (saved.isNotEmpty()) setText(saved)
        }
        fields[key] = editor
        addView(editor, LinearLayout.LayoutParams(-1, (resources.displayMetrics.density * 48).toInt()).apply { bottomMargin = pad / 2 })
        layoutParams = LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = pad / 2 }
    }
}
