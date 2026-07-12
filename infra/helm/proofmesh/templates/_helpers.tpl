{{- define "proofmesh.name" -}}proofmesh{{- end -}}
{{- define "proofmesh.labels" -}}
app.kubernetes.io/name: {{ include "proofmesh.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
{{- end -}}
