// CIRVALT MODULE
// ID: CV-P01-NETWORK-d4f4b3cd-e41b-4e58-afd0-5e89abd73ad6
// DOMAIN: NETWORK
// PURPOSE: android/app/src/main/java/org/cirvalt/core/MainActivity.kt
// CIRVALT MODULE: CV-NETWORK-SECTION-4b2037a8-4d49-4bb5-88d0-21046e1a89d8 | Responsabilidade: android/app/src/main/java/org/cirvalt/core/MainActivity.kt. Mantenha esta lógica neste módulo e conecte outros domínios por contratos explícitos.
package org.cirvalt.core

import ai.onnxruntime.OnnxTensor
import ai.onnxruntime.OrtEnvironment
import ai.onnxruntime.OrtSession
import android.Manifest
import android.content.pm.PackageManager
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.graphics.RectF
import android.graphics.Typeface
import android.graphics.drawable.GradientDrawable
import android.hardware.camera2.CaptureRequest
import android.os.Bundle
import android.os.SystemClock
import android.view.Gravity
import android.view.View
import android.widget.Button
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.TextView
import android.text.InputType
import android.text.Editable
import android.text.TextWatcher
import androidx.appcompat.app.AppCompatActivity
import androidx.camera.core.Camera
import androidx.camera.core.CameraSelector
import androidx.camera.core.ImageAnalysis
import androidx.camera.core.ImageCapture
import androidx.camera.core.ImageCaptureException
import androidx.camera.core.Preview
import androidx.camera.core.FocusMeteringAction
import androidx.camera.camera2.interop.Camera2CameraControl
import androidx.camera.camera2.interop.Camera2CameraInfo
import androidx.camera.camera2.interop.CaptureRequestOptions
import androidx.camera.lifecycle.ProcessCameraProvider
import androidx.camera.view.PreviewView
import androidx.core.app.ActivityCompat
import androidx.core.content.ContextCompat
import org.json.JSONObject
import java.io.ByteArrayOutputStream
import java.io.File
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.nio.FloatBuffer
import java.util.UUID
import java.util.ArrayDeque
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.Executors
import java.util.concurrent.TimeUnit
import kotlin.math.exp
import kotlin.math.min
import kotlin.math.roundToInt
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.Response
import okhttp3.WebSocket
import okhttp3.WebSocketListener
import okio.ByteString.Companion.toByteString

class MainActivity : AppCompatActivity() {
    private val cameraExecutor = Executors.newSingleThreadExecutor()
    private val networkExecutor = Executors.newSingleThreadExecutor()
    private var capture: ImageCapture? = null
    private var camera: Camera? = null
    private var frameSocket: WebSocket? = null
    private var emptyBackground: IntArray? = null
    private var calibrateNextFrame = false
    private var ortEnv: OrtEnvironment? = null
    private var ortSession: OrtSession? = null
    private lateinit var status: TextView
    private lateinit var preview: PreviewView
    private lateinit var detectionOverlay: DetectionOverlay
    private lateinit var serverField: EditText
    private lateinit var tokenField: EditText
    private lateinit var streamButton: Button
    private lateinit var consentButton: Button
    private lateinit var torchButton: Button
    private lateinit var headline: TextView
    private lateinit var detail: TextView
    private lateinit var shapeState: TextView
    private lateinit var connectionPanel: LinearLayout
    private var streaming = false
    private var consent = false
    private var torchOn = false
    private var cameraStabilized = false
    private var lastFrameMs = 0L
    private var lastSavedMs = 0L
    private var stableCount = 0
    private var lastLabel = ""
    private var eventId: String? = null
    private var eventFramesSaved = 0
    private var frameSequence = 0
    private var lastBox: RectF? = null
    private var lastShape: String = "insufficient"
    private var threshold = 1.01f
    private var imageSize = 224
    private var resizeSide = 256
    private var classes = emptyList<String>()
    private val pendingFrameTimes = ConcurrentHashMap<Long, Long>()
    private val rttSamples = ArrayDeque<Long>()
    private val wsClient by lazy { OkHttpClient.Builder().pingInterval(20, TimeUnit.SECONDS).retryOnConnectionFailure(true).build() }
    private var mean = floatArrayOf(0.485f, 0.456f, 0.406f)
    private var std = floatArrayOf(0.229f, 0.224f, 0.225f)
    private val density get() = resources.displayMetrics.density
    private val ink = Color.rgb(16, 39, 70)
    private val panel = Color.rgb(25, 49, 79)
    private val muted = Color.rgb(199, 213, 229)
    private val paper = Color.rgb(255, 255, 255)
    private val accent = Color.rgb(35, 89, 181)
    private fun dp(value: Int) = (value * density).roundToInt()

    private fun cardBackground(color: Int, radius: Int = 12): GradientDrawable = GradientDrawable().apply {
        setColor(color); cornerRadius = dp(radius).toFloat()
    }

    private fun styledText(value: String, size: Float, color: Int, bold: Boolean = false) = TextView(this).apply {
        text = value; textSize = size; setTextColor(color); if (bold) typeface = Typeface.create("sans-serif", Typeface.BOLD)
    }

    private fun styledButton(value: String, primary: Boolean = false) = Button(this).apply {
        text = value; textSize = 13f; isAllCaps = false; setTextColor(paper)
        background = cardBackground(if (primary) accent else Color.rgb(44, 49, 50), 10)
        minHeight = dp(48); stateListAnimator = null; setPadding(dp(12), 0, dp(12), 0)
    }

    private fun friendlyClass(value: String): String = when (value.lowercase()) {
        "paper" -> "papel"; "cardboard" -> "papelão"; "plastic" -> "plástico"; "metal" -> "metal"
        "glass" -> "vidro"; "organic" -> "orgânico"; "textile" -> "tecido"; "other", "unknown" -> "desconhecido"
        else -> value
    }

    override fun onCreate(state: Bundle?) {
        super.onCreate(state)
        window.statusBarColor = ink; window.navigationBarColor = ink
        window.decorView.systemUiVisibility = 0
        val root = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(dp(12), dp(8), dp(12), dp(8)); setBackgroundColor(ink) }
        val topBar = LinearLayout(this).apply { gravity = Gravity.CENTER_VERTICAL; setPadding(dp(4), 0, dp(4), 0) }
        val brand = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
        brand.addView(styledText("CIRVALT ONE", 18f, paper, true))
        brand.addView(styledText("P01 · PILOTO IOT", 10f, muted, true))
        val liveBadge = styledText("●  CÂMERA LOCAL", 11f, paper, true).apply { gravity = Gravity.CENTER_VERTICAL; setPadding(dp(10), dp(8), dp(10), dp(8)); background = cardBackground(panel, 20) }
        topBar.addView(brand, LinearLayout.LayoutParams(0, -2, 1f)); topBar.addView(liveBadge)
        preview = PreviewView(this).apply { scaleType = PreviewView.ScaleType.FILL_CENTER }
        detectionOverlay = DetectionOverlay(this)
        val cameraLayer = android.widget.FrameLayout(this).apply {
            layoutParams = LinearLayout.LayoutParams(-1, 0, 1f).apply { topMargin = dp(10); bottomMargin = dp(10) }
            background = cardBackground(Color.BLACK, 16)
            addView(preview, android.widget.FrameLayout.LayoutParams(-1, -1))
            addView(detectionOverlay, android.widget.FrameLayout.LayoutParams(-1, -1))
        }
        status = styledText("ANÁLISE LOCAL · review_only", 11f, muted).apply { setPadding(dp(4), dp(5), dp(4), dp(5)) }
        val resultCard = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(dp(16), dp(12), dp(16), dp(12)); background = cardBackground(panel, 14) }
        resultCard.addView(styledText("SUGESTÃO VISUAL · NÃO É CONFIRMAÇÃO DO MATERIAL", 10f, muted, true))
        headline = styledText("Aponte para um item", 22f, paper, true).apply { setPadding(0, dp(5), 0, dp(1)) }
        detail = styledText("Sem bandeja calibrada · região central é apenas um guia", 12f, muted)
        resultCard.addView(headline); resultCard.addView(detail)
        val facts = LinearLayout(this).apply { gravity = Gravity.CENTER_VERTICAL; setPadding(0, dp(8), 0, 0) }
        shapeState = styledText("FORMA VISUAL  ·  aguardando quadros", 11f, muted, true)
        val moisture = styledText("SECURA  ·  não medida", 11f, muted, true).apply { gravity = Gravity.END }
        facts.addView(shapeState, LinearLayout.LayoutParams(0, -2, 1f)); facts.addView(moisture)
        resultCard.addView(facts)

        serverField = EditText(this).apply { hint = "http://IP-DO-NOTEBOOK:8765"; setSingleLine(true); textSize = 13f; setTextColor(paper); setHintTextColor(muted); inputType = InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_VARIATION_URI; setPadding(dp(12), 0, dp(12), 0); background = cardBackground(Color.rgb(38, 42, 43), 8) }
        tokenField = EditText(this).apply { hint = "Token local"; setSingleLine(true); textSize = 13f; setTextColor(paper); setHintTextColor(muted); inputType = InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_VARIATION_PASSWORD; setPadding(dp(12), 0, dp(12), 0); background = cardBackground(Color.rgb(38, 42, 43), 8) }
        val prefs = getSharedPreferences("cirvalt_local", MODE_PRIVATE)
        serverField.setText(prefs.getString("server", "")); tokenField.setText(prefs.getString("token", ""))
        val persist = object : TextWatcher {
            override fun beforeTextChanged(s: CharSequence?, start: Int, count: Int, after: Int) = Unit
            override fun onTextChanged(s: CharSequence?, start: Int, before: Int, count: Int) = Unit
            override fun afterTextChanged(s: Editable?) { prefs.edit().putString("server", serverField.text.toString()).putString("token", tokenField.text.toString()).apply() }
        }
        serverField.addTextChangedListener(persist); tokenField.addTextChangedListener(persist)
        connectionPanel = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; visibility = View.GONE; setPadding(0, dp(8), 0, 0) }
        connectionPanel.addView(serverField, LinearLayout.LayoutParams(-1, dp(48)))
        connectionPanel.addView(tokenField, LinearLayout.LayoutParams(-1, dp(48)).apply { topMargin = dp(6) })

        val row = LinearLayout(this).apply { gravity = Gravity.CENTER_VERTICAL }
        streamButton = styledButton("Iniciar transmissão", true).apply { setOnClickListener { toggleStreaming() } }
        consentButton = styledButton("Coleta desligada").apply { setOnClickListener { toggleConsent() } }
        torchButton = styledButton("Flash desligado").apply { setOnClickListener { unlockCamera(); torchOn = !torchOn; camera?.cameraControl?.enableTorch(torchOn); text = if (torchOn) "Flash ligado" else "Flash desligado" } }
        row.addView(torchButton, LinearLayout.LayoutParams(0, dp(50), 1f).apply { marginEnd = dp(8) })
        row.addView(streamButton, LinearLayout.LayoutParams(0, dp(50), 1.5f))
        val secondary = LinearLayout(this).apply { gravity = Gravity.CENTER_VERTICAL }
        val settingsButton = styledButton("Conexão ▾").apply { setOnClickListener { connectionPanel.visibility = if (connectionPanel.visibility == View.VISIBLE) View.GONE else View.VISIBLE; text = if (connectionPanel.visibility == View.VISIBLE) "Conexão ▴" else "Conexão ▾" } }
        val stabilize = styledButton("Travar AE/AWB").apply { setOnClickListener { focusAndStabilize() } }
        val calibrate = styledButton("Calibrar bandeja").apply { setOnClickListener { calibrateNextFrame = true; status.text = "Calibrando · mantenha a bandeja vazia e imóvel" } }
        secondary.addView(settingsButton, LinearLayout.LayoutParams(0, dp(46), 1f).apply { marginEnd = dp(6) })
        secondary.addView(stabilize, LinearLayout.LayoutParams(0, dp(46), 1f).apply { marginEnd = dp(6) })
        secondary.addView(calibrate, LinearLayout.LayoutParams(0, dp(46), 1f))
        root.addView(topBar, LinearLayout.LayoutParams(-1, dp(48)))
        root.addView(cameraLayer)
        root.addView(resultCard, LinearLayout.LayoutParams(-1, -2))
        root.addView(status, LinearLayout.LayoutParams(-1, -2))
        root.addView(row, LinearLayout.LayoutParams(-1, dp(50)))
        root.addView(secondary, LinearLayout.LayoutParams(-1, dp(46)).apply { topMargin = dp(6) })
        root.addView(consentButton, LinearLayout.LayoutParams(-1, dp(44)).apply { topMargin = dp(6) })
        root.addView(connectionPanel)
        setContentView(root)
        loadModelMetadata()
        if (ContextCompat.checkSelfPermission(this, Manifest.permission.CAMERA) == PackageManager.PERMISSION_GRANTED) startCamera()
        else ActivityCompat.requestPermissions(this, arrayOf(Manifest.permission.CAMERA), 10)
    }

    private fun loadModelMetadata() {
        try {
            val meta = assets.open("cirvalt_model_meta.json").bufferedReader().use { JSONObject(it.readText()) }
            val labels = meta.getJSONArray("classes"); classes = (0 until labels.length()).map { labels.getString(it) }
            threshold = meta.getDouble("confidence_threshold").toFloat(); imageSize = meta.getInt("image_size"); resizeSide = meta.getInt("resize_shorter_side")
            val m = meta.getJSONArray("mean"); mean = FloatArray(3) { m.getDouble(it).toFloat() }; val s = meta.getJSONArray("std"); std = FloatArray(3) { s.getDouble(it).toFloat() }
        } catch (e: Exception) { status.text = "Classificador experimental ausente: ${e.javaClass.simpleName}" }
    }

    override fun onRequestPermissionsResult(code: Int, permissions: Array<out String>, results: IntArray) { super.onRequestPermissionsResult(code, permissions, results); if (code == 10 && results.firstOrNull() == PackageManager.PERMISSION_GRANTED) startCamera() }

    private fun startCamera() {
        val future = ProcessCameraProvider.getInstance(this)
        future.addListener({
            val provider = future.get(); val prev = Preview.Builder().build().also { it.setSurfaceProvider(preview.surfaceProvider) }
            capture = ImageCapture.Builder().setCaptureMode(ImageCapture.CAPTURE_MODE_MINIMIZE_LATENCY).build()
            val analysis = ImageAnalysis.Builder().setBackpressureStrategy(ImageAnalysis.STRATEGY_KEEP_ONLY_LATEST).setTargetResolution(android.util.Size(640, 480)).build()
            analysis.setAnalyzer(cameraExecutor) { frame ->
                val now = SystemClock.elapsedRealtime()
                if (now - lastFrameMs < 650) { frame.close(); return@setAnalyzer }
                lastFrameMs = now
                try {
                    var bitmap = frame.toBitmap()
                    if (frame.imageInfo.rotationDegrees != 0) {
                        val matrix = android.graphics.Matrix().apply { postRotate(frame.imageInfo.rotationDegrees.toFloat()) }
                        val rotated = Bitmap.createBitmap(bitmap, 0, 0, bitmap.width, bitmap.height, matrix, true); bitmap.recycle(); bitmap = rotated
                    }
                    analyze(bitmap, now)
                    bitmap.recycle()
                } catch (e: Exception) { runOnUiThread { status.text = "Análise: ${e.javaClass.simpleName}" } }
                finally { frame.close() }
            }
            try { provider.unbindAll(); camera = provider.bindToLifecycle(this, CameraSelector.DEFAULT_BACK_CAMERA, prev, capture, analysis); status.text = "Câmera pronta · detector local · transmissão desligada" }
            catch (e: Exception) { status.text = "Falha ao abrir câmera: ${e.javaClass.simpleName}" }
        }, ContextCompat.getMainExecutor(this))
    }

    private fun analyze(bitmap: Bitmap, now: Long) {
        val small = Bitmap.createScaledBitmap(bitmap, 160, 120, true)
        val sample = IntArray(160 * 120); small.getPixels(sample, 0, 160, 0, 0, 160, 120); small.recycle()
        if (calibrateNextFrame) {
            emptyBackground = sample; calibrateNextFrame = false
            runOnUiThread { status.text = "Fundo calibrado só na memória. Coloque um objeto para localizar sua silhueta." }
            return
        }
        val detected = emptyBackground?.let { foregroundBounds(sample, it) }
        val calibrated = emptyBackground != null
        val candidate = detected ?: if (!calibrated) RectF(.20f, .15f, .80f, .85f) else null
        val box = candidate?.let { RectF(it.left * bitmap.width, it.top * bitmap.height, it.right * bitmap.width, it.bottom * bitmap.height) }
        val generic = if (detected != null) "silhueta/fundo" else if (!calibrated) "guia central (calibre bandeja vazia)" else "sem silhueta destacada"
        val material = if (box != null) classifyCrop(bitmap, box) else Prediction("unknown", "unknown", 0f)
        val normalized = box?.let { RectF(it.left / bitmap.width, it.top / bitmap.height, it.right / bitmap.width, it.bottom / bitmap.height) }
        val stability = shapeStability(normalized)
        val label = if (detected == null) "GUIA · palpite: ${material.suggestion} (${material.confidencePct}%)" else "SILHUETA · ${material.label} (${material.confidencePct}%)"
        val bounds = normalized
        runOnUiThread {
            detectionOverlay.update(bounds, label, bitmap.width, bitmap.height)
            if (detected == null) {
                headline.text = if (box == null || material.suggestion == "unknown") "Sem palpite confiável" else "Palpite: ${friendlyClass(material.suggestion)}"
                detail.text = if (calibrated) "Guia central · silhueta ainda não destacada" else "Guia central · objeto não detectado; calibre só com bandeja vazia"
                shapeState.text = "FORMA VISUAL  ·  sem objeto rastreado"
            } else {
                headline.text = if (material.label == "unknown") "Material incerto" else friendlyClass(material.label).replaceFirstChar { it.uppercase() }
                detail.text = "Sugestão visual · ${material.confidencePct}% · ${material.latencyMs} ms"
                shapeState.text = "FORMA VISUAL  ·  ${when (stability) { "stable" -> "estável"; "variable" -> "variável"; else -> "analisando" }}"
            }
            status.text = if (streaming) "TRANSMISSÃO LOCAL · review_only" else "ANÁLISE LOCAL · review_only"
        }
        if (detected != null && material.label != "unknown" && material.confidence >= threshold) {
            if (lastLabel == material.label && stability == "stable") stableCount++ else { stableCount = 1; eventId = UUID.randomUUID().toString(); eventFramesSaved = 0 }
            lastLabel = material.label
        } else { stableCount = 0; eventId = null; lastLabel = "" }
        if (streaming && now - lastSavedMs >= 650) {
            lastSavedMs = now; frameSequence++
            val saveEvent = eventId.takeIf { stableCount >= 3 && eventFramesSaved < 5 }
            val stateEvent = eventId.takeIf { stableCount >= 3 }
            val safePrediction = if (detected == null) Prediction("unknown", material.suggestion, material.confidence, material.latencyMs) else material
            sendFrame(bitmap, safePrediction, generic, stateEvent, frameSequence, stability, saveEvent != null)
            if (saveEvent != null && consent) eventFramesSaved++
        }
    }

    private fun foregroundBounds(pixels: IntArray, background: IntArray): RectF? {
        val w=160; val h=120; val active=BooleanArray(w*h)
        for (i in pixels.indices) {
            val a=pixels[i]; val b=background[i]
            val delta=kotlin.math.abs(((a shr 16) and 255)-((b shr 16) and 255))+kotlin.math.abs(((a shr 8) and 255)-((b shr 8) and 255))+kotlin.math.abs((a and 255)-(b and 255))
            active[i]=delta>78
        }
        val visited=BooleanArray(w*h); val queue=IntArray(w*h); var bestCount=0; var bestL=0; var bestT=0; var bestR=0; var bestB=0
        for (start in 0 until w*h) {
            if (!active[start] || visited[start]) continue
            var head=0; var tail=0; queue[tail++]=start; visited[start]=true
            var count=0; var l=w; var t=h; var r=0; var b=0
            while(head<tail) {
                val p=queue[head++]; val x=p%w; val y=p/w; count++; l=min(l,x); t=min(t,y); r=maxOf(r,x); b=maxOf(b,y)
                val neighbors=intArrayOf(if(x>0)p-1 else -1,if(x<w-1)p+1 else -1,if(y>0)p-w else -1,if(y<h-1)p+w else -1)
                for(q in neighbors) if(q>=0 && active[q] && !visited[q]) { visited[q]=true; queue[tail++]=q }
            }
            if(count>bestCount) { bestCount=count; bestL=l; bestT=t; bestR=r; bestB=b }
        }
        if(bestCount<160 || bestCount>w*h*.72 || bestR-bestL<10 || bestB-bestT<10) return null
        val padX=(bestR-bestL)*.035f; val padY=(bestB-bestT)*.035f
        return RectF(((bestL-padX).coerceAtLeast(0f))/w,((bestT-padY).coerceAtLeast(0f))/h,((bestR+padX).coerceAtMost((w-1).toFloat()))/w,((bestB+padY).coerceAtMost((h-1).toFloat()))/h)
    }

    private data class Prediction(val label: String, val suggestion: String, val confidence: Float, val latencyMs: Long = 0) { val confidencePct get() = (confidence * 100).roundToInt() }

    private fun classifyCrop(source: Bitmap, box: RectF): Prediction {
        val start = SystemClock.elapsedRealtime()
        val left = box.left.toInt().coerceIn(0, source.width - 1); val top = box.top.toInt().coerceIn(0, source.height - 1)
        val width = box.width().toInt().coerceAtLeast(1).coerceAtMost(source.width - left); val height = box.height().toInt().coerceAtLeast(1).coerceAtMost(source.height - top)
        val crop = Bitmap.createBitmap(source, left, top, width, height)
        val inputBitmap = centerCrop(crop); crop.recycle(); val input = preprocess(inputBitmap); inputBitmap.recycle()
        return try {
            val session = session(); val name = session.inputNames.iterator().next()
            val tensor = OnnxTensor.createTensor(ortEnv, FloatBuffer.wrap(input), longArrayOf(1, 3, imageSize.toLong(), imageSize.toLong()))
            val result = try { session.run(mapOf(name to tensor)) } finally { tensor.close() }
            val logits = try { flatten(result[0].value) } finally { result.close() }
            val scores = softmax(logits); val best = scores.indices.maxByOrNull { scores[it] } ?: return Prediction("unknown", "unknown", 0f)
            val raw = classes.getOrElse(best) { "unknown" }; val confidence = scores[best]
            Prediction(if (confidence >= threshold) raw else "unknown", raw, confidence, SystemClock.elapsedRealtime() - start)
        } catch (_: Exception) { Prediction("unknown", "unknown", 0f, SystemClock.elapsedRealtime() - start) }
    }

    private fun session(): OrtSession = ortSession ?: synchronized(this) {
        ortSession ?: run { val bytes = assets.open("cirvalt_mobilenetv3.onnx").use { it.readBytes() }; val options = OrtSession.SessionOptions(); options.setIntraOpNumThreads(2); try { ortEnv = OrtEnvironment.getEnvironment(); ortEnv!!.createSession(bytes, options).also { ortSession = it } } finally { options.close() } }
    }

    private fun centerCrop(source: Bitmap): Bitmap {
        val scale = resizeSide.toFloat() / min(source.width, source.height); val w = (source.width * scale).roundToInt(); val h = (source.height * scale).roundToInt()
        val scaled = Bitmap.createScaledBitmap(source, w, h, true); val left = ((w - imageSize) / 2).coerceAtLeast(0); val top = ((h - imageSize) / 2).coerceAtLeast(0)
        val cropped = Bitmap.createBitmap(scaled, left, top, imageSize, imageSize); if (scaled !== cropped) scaled.recycle(); return cropped
    }

    private fun shapeStability(box: RectF?): String {
        if (box == null) { lastBox = null; return "insufficient" }
        val old = lastBox; lastBox = RectF(box)
        if (old == null) return "insufficient"
        val centerMove = kotlin.math.hypot((box.centerX() - old.centerX()).toDouble(), (box.centerY() - old.centerY()).toDouble())
        val scale = kotlin.math.hypot(old.width().toDouble(), old.height().toDouble()).coerceAtLeast(0.01)
        val shapeDelta = kotlin.math.abs(box.width() / box.height().coerceAtLeast(0.01f) - old.width() / old.height().coerceAtLeast(0.01f))
        lastShape = if (centerMove / scale < .08 && shapeDelta < .12) "stable" else "variable"
        return lastShape
    }

    private fun sendFrame(bitmap: Bitmap, prediction: Prediction, generic: String, id: String?, seq: Int, stability: String, retainSample: Boolean) {
        val socket = frameSocket ?: return
        if (!streaming || socket.queueSize() > 1_500_000L) return // backpressure: discard stale frames, never build a latency queue
        val frameCopy = bitmap.copy(Bitmap.Config.ARGB_8888, false) ?: return
        networkExecutor.execute {
            try {
                val jpeg = ByteArrayOutputStream().also { frameCopy.compress(Bitmap.CompressFormat.JPEG, 68, it) }.toByteArray()
                val meta = JSONObject().put("consent", consent && retainSample).put("event_id", id)
                    .put("seq", seq).put("timestamp", System.currentTimeMillis()).put("device", "Android app foreground")
                    .put("model_version", "cirvalt-mobilenet-experimental-v1").put("lighting", "camera_auto")
                    .put("torch", torchOn).put("shape_stability", stability).put("shape_change", stability)
                    .put("mode", if (id != null) "WAITING_HUMAN_REVIEW" else "SCANNING")
                    .put("prediction", JSONObject().put("label", prediction.label).put("suggestion", prediction.suggestion)
                        .put("confidence", prediction.confidence).put("latency_ms", prediction.latencyMs).put("generic_object", generic))
                    .toString().toByteArray(Charsets.UTF_8)
                if (meta.size > 16_384 || jpeg.isEmpty()) return@execute
                val packet = ByteBuffer.allocate(2 + meta.size + jpeg.size).order(ByteOrder.BIG_ENDIAN)
                    .putShort(meta.size.toShort()).put(meta).put(jpeg).array()
                val key = seq.toLong()
                pendingFrameTimes[key] = SystemClock.elapsedRealtime()
                if (!socket.send(packet.toByteString())) pendingFrameTimes.remove(key)
            } catch (_: Exception) {
                runOnUiThread { if (streaming) status.text = "FALHA AO ENFILEIRAR FRAME · reconecte" }
            } finally { frameCopy.recycle() }
        }
    }

    private fun toggleStreaming() {
        if (streaming) {
            streaming = false; pendingFrameTimes.clear(); frameSocket?.close(1000, "user stop"); frameSocket = null
            streamButton.text = "Iniciar transmissão"; status.text = "TRANSMISSÃO ENCERRADA"; return
        }
        if (serverField.text.isNullOrBlank() || tokenField.text.toString().trim().length < 24) { status.text = "Informe URL local e token (mínimo 24 caracteres). Nenhum frame foi enviado."; return }
        val base = serverField.text.toString().trim().trimEnd('/')
        val wsBase = when { base.startsWith("https://") -> "wss://" + base.removePrefix("https://"); base.startsWith("http://") -> "ws://" + base.removePrefix("http://"); else -> { status.text = "Use URL http:// ou https:// do servidor local"; return } }
        val request = try { Request.Builder().url("$wsBase/ws/frame").header("Authorization", "Bearer ${tokenField.text.toString().trim()}").build() }
            catch (_: Exception) { status.text = "URL do servidor inválida"; return }
        streaming = true; streamButton.text = "Conectando…"; status.text = "ABRINDO CANAL WEBSOCKET LOCAL…"
        frameSocket = wsClient.newWebSocket(request, object : WebSocketListener() {
            override fun onOpen(webSocket: WebSocket, response: Response) {
                frameSocket = webSocket
                runOnUiThread { if (streaming) { streamButton.text = "Parar transmissão"; status.text = "WEBSOCKET ATIVO · vídeo binário local" } }
            }
            override fun onMessage(webSocket: WebSocket, text: String) {
                try {
                    val ack = JSONObject(text).optLong("ack", -1L)
                    val sent = pendingFrameTimes.remove(ack) ?: return
                    val rtt = (SystemClock.elapsedRealtime() - sent).coerceAtLeast(0)
                    val values = synchronized(rttSamples) { rttSamples.addLast(rtt); while (rttSamples.size > 40) rttSamples.removeFirst(); rttSamples.toList().sorted() }
                    if (values.size >= 3) {
                        val p50 = values[(values.size * .50).toInt().coerceAtMost(values.lastIndex)]
                        val p95 = values[((values.size * .95).toInt()).coerceAtMost(values.lastIndex)]
                        runOnUiThread { if (streaming) status.text = "WEBSOCKET · RTT p50 ${p50}ms / p95 ${p95}ms · review_only" }
                    }
                } catch (_: Exception) { }
            }
            override fun onFailure(webSocket: WebSocket, t: Throwable, response: Response?) {
                pendingFrameTimes.clear(); frameSocket = null
                runOnUiThread { if (streaming) { streaming = false; streamButton.text = "Reconectar"; status.text = "WEBSOCKET · ${response?.code ?: t.javaClass.simpleName}" } }
            }
            override fun onClosed(webSocket: WebSocket, code: Int, reason: String) {
                if (streaming) runOnUiThread { status.text = "CANAL WEBSOCKET ENCERRADO · $code" }
            }
        })
    }

    private fun toggleConsent() { consent = !consent; consentButton.text = if (consent) "COLETA ATIVA · toque para parar" else "COLETA DESLIGADA · nenhuma imagem é guardada"; consentButton.setTextColor(if (consent) accent else paper); status.text = if (consent) "COLETA CONSENTIDA · esta sessão pode guardar frames para revisão" else "COLETA DESLIGADA · nenhum frame será guardado" }

    private fun unlockCamera() {
        val active = camera ?: return
        try {
            val options = CaptureRequestOptions.Builder().setCaptureRequestOption(CaptureRequest.CONTROL_AE_LOCK, false).setCaptureRequestOption(CaptureRequest.CONTROL_AWB_LOCK, false).build()
            Camera2CameraControl.from(active.cameraControl).setCaptureRequestOptions(options)
        } catch (_: Exception) { }
        active.cameraControl.cancelFocusAndMetering(); cameraStabilized = false
    }

    private fun focusAndStabilize() {
        val active = camera ?: return; val info = Camera2CameraInfo.from(active.cameraInfo)
        val ae = info.getCameraCharacteristic(android.hardware.camera2.CameraCharacteristics.CONTROL_AE_LOCK_AVAILABLE) == true; val awb = info.getCameraCharacteristic(android.hardware.camera2.CameraCharacteristics.CONTROL_AWB_LOCK_AVAILABLE) == true
        if (!ae || !awb) { status.text = "Trava AE/AWB indisponível; câmera automática."; return }
        val options = CaptureRequestOptions.Builder().setCaptureRequestOption(CaptureRequest.CONTROL_AE_LOCK, true).setCaptureRequestOption(CaptureRequest.CONTROL_AWB_LOCK, true).build()
        Camera2CameraControl.from(active.cameraControl).setCaptureRequestOptions(options).addListener({ cameraStabilized = true; status.text = "AE/AWB estabilizados; foco deste celular é fixo." }, ContextCompat.getMainExecutor(this))
    }

    private fun preprocess(bitmap: Bitmap): FloatArray {
        val pixels = IntArray(imageSize * imageSize); bitmap.getPixels(pixels, 0, imageSize, 0, 0, imageSize, imageSize); val plane = imageSize * imageSize; val output = FloatArray(3 * plane)
        for (i in pixels.indices) { val p = pixels[i]; output[i] = (((p shr 16) and 255) / 255f - mean[0]) / std[0]; output[plane+i] = (((p shr 8) and 255) / 255f - mean[1]) / std[1]; output[2*plane+i] = ((p and 255) / 255f - mean[2]) / std[2] }
        return output
    }
    private fun flatten(value: Any): FloatArray = when (value) { is FloatArray -> value; is Array<*> -> { val parts = value.map { flatten(it!!) }; FloatArray(parts.sumOf { it.size }).also { out -> var offset=0; for (part in parts) { part.copyInto(out, offset); offset += part.size } } }; else -> throw IllegalStateException("model_output") }
    private fun softmax(values: FloatArray): FloatArray { val max = values.maxOrNull() ?: return FloatArray(0); val exp = FloatArray(values.size) { exp((values[it]-max).toDouble()).toFloat() }; val sum=exp.sum().coerceAtLeast(1e-12f); return FloatArray(exp.size) { exp[it]/sum } }

    override fun onDestroy() { streaming = false; frameSocket?.close(1001, "activity destroyed"); frameSocket = null; wsClient.dispatcher.executorService.shutdown(); ortSession?.close(); ortEnv?.close(); cameraExecutor.shutdown(); networkExecutor.shutdown(); super.onDestroy() }

    private inner class DetectionOverlay(context: android.content.Context) : android.view.View(context) {
        private val boxPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply { color = Color.rgb(245, 247, 244); style = Paint.Style.STROKE; strokeWidth = 2.5f * density }
        private val textPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply { color = Color.WHITE; textSize = 14f * density; typeface = Typeface.create("sans-serif-medium", Typeface.BOLD) }
        private val background = Paint(Paint.ANTI_ALIAS_FLAG).apply { color = Color.argb(220, 11, 13, 14) }
        private var norm: RectF? = null; private var caption: String = ""; private var sourceWidth=1; private var sourceHeight=1
        fun update(rect: RectF?, label: String, bitmapWidth: Int, bitmapHeight: Int) { norm = rect?.let { RectF(it) }; caption = label; sourceWidth=bitmapWidth; sourceHeight=bitmapHeight; postInvalidate() }
        override fun onDraw(canvas: Canvas) { super.onDraw(canvas); val r=norm ?: return; val scale=maxOf(width.toFloat()/sourceWidth,height.toFloat()/sourceHeight); val dx=(width-sourceWidth*scale)/2; val dy=(height-sourceHeight*scale)/2; val rect=RectF(dx+r.left*sourceWidth*scale,dy+r.top*sourceHeight*scale,dx+r.right*sourceWidth*scale,dy+r.bottom*sourceHeight*scale); canvas.drawRoundRect(rect,8f*density,8f*density,boxPaint); val baseline=(rect.top-10*density).coerceAtLeast(22*density); val tw=textPaint.measureText(caption); val lineLeft=rect.left.coerceIn(0f,width.toFloat()); val lineRight=(lineLeft+tw+18*density).coerceAtMost(width.toFloat()); canvas.drawRect(lineLeft,baseline-20*density,lineRight,baseline+4*density,background); canvas.drawText(caption,lineLeft+8*density,baseline,textPaint); canvas.drawLine(lineLeft,baseline+5*density,lineRight,baseline+5*density,boxPaint) }
    }
}
