$origen = "C:\Users\admin\Desktop\server\txData\default"
$destino = "Copias de seguridad:/txData"

# sincroniza solo archivos nuevos o modificados
rclone copy $origen $destino --update