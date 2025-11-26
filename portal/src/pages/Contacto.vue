<template>
	<div class="contact-page">
		<h1>Contacto</h1>

		<p>
			Si preferís, escribinos directamente a
			<a :href="`mailto:${supportEmail}`">{{ supportEmail }}</a>
		</p>

		<form class="contact-form" @submit.prevent="handleSubmit" v-if="!sent">
			<label>
				Nombre
				<input v-model="form.name" type="text" required />
			</label>

			<label>
				Correo electrónico
				<input v-model="form.email" type="email" required />
			</label>

			<label>
				Mensaje
				<textarea v-model="form.message" rows="6" required></textarea>
			</label>

			<div class="actions">
				<button type="submit">Enviar</button>
			</div>
		</form>

		<div v-else class="sent">
			<p>Gracias — tu mensaje fue enviado (simulado).</p>
			<button @click="reset">Enviar otro mensaje</button>
		</div>
	</div>
</template>

<script setup>
import { ref } from 'vue'

const supportEmail = 'soporte@proyecto2025.linti.unlp.edu.ar'

const form = ref({ name: '', email: '', message: '' })
const sent = ref(false)

function handleSubmit() {
	console.log('Contacto enviado (simulado):', form.value)
	sent.value = true
}

function reset() {
	form.value = { name: '', email: '', message: '' }
	sent.value = false
}
</script>

<style scoped>
.contact-page {
	max-width: 720px;
	margin: 0 auto;
	padding: 1rem;
}

.contact-form label {
	display: block;
	margin-bottom: 0.75rem;
}

.contact-form input,
.contact-form textarea {
	width: 100%;
	padding: 0.5rem;
	margin-top: 0.25rem;
	border: 1px solid #d0d7de;
	border-radius: 4px;
	box-sizing: border-box;
}

.actions {
	margin-top: 0.75rem;
}

button {
	background: #2b7ae4;
	color: white;
	border: none;
	padding: 0.6rem 1rem;
	border-radius: 6px;
	cursor: pointer;
}

.sent {
	padding: 1rem;
	background: #f6f9fb;
	border-radius: 6px;
}
</style>

