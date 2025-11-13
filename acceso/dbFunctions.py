import MySQLdb as mdb
import sys
import os
import time
import logging

event_type_d = {"entrada":2, "start":1, "error_dia":3, "error_noi":4, "remote":5, "button":6, "end":7}

estado_tarjeta = [0,1,2]
log_ingresos_eventos={"ingreso":1, "nueva":2, "bloqueada":3, "libre":4, "no autorizada":5, "boton":6}




def openDB():
	"""Funcion que abre una conexion a una base de datos. Devuelve el objeto conexion."""
	try:
		con = mdb.connect('localhost', 'root', 'root', 'acceso-lab')
		logging.debug("Conexion a la base de datos exitosa.")
		return con
	except mdb.Error, e: 
	    print "Error %d: %s" % (e.args[0],e.args[1])
	    print "error"
	    logging.error("No se puede conectar con la base de datos. Error numero: %d.", e.args[0])
	    time.sleep(5)
	    os.system("sudo service mysql restart")
	    time.sleep(5)
	    os.system("sudo /etc/init.d/acceso.sh restart")

def closeDB(con):
	"""Funcion que cierra una conexion a una base de datos. Recibe el objeto conexion."""
	try:
		con.close()
		logging.debug("Cierro la conexion a la base de datos.")
	except mdb.Error, e: 
	    print "Error %d: %s" % (e.args[0],e.args[1])
	    logging.error("No se puede cerrar la conexion a la basde de datos. Error numero: %d.", e.args[0])

def commitDB(con):
	"""Funcion que aplica los cambios realizados sobre una base de datos."""
	try:
		con.commit()
	except mdb.Error, e: 
	    print "Error %d: %s" % (e.args[0],e.args[1])
	    logging.error("Error al commitear. Error numero: %d.", e.args[0])

def borrarTabla(con, tabla):
	"""Funcion que limpia una tabla de una base de datos."""
	cur = con.cursor()
	try:
		cur.execute("TRUNCATE TABLE %s" % (tabla))
		cur.close()
	except mdb.Error, e: 
	    print "Error %d: %s" % (e.args[0],e.args[1])

#funciones de alta y baja de tarjetas

def altaPersona(con, nombre, apellido, nivel=0):
	"""Funcion que agrega una persona a la base de datos de personas."""
	cur = con.cursor()

	try:
		cur.execute("INSERT INTO personas (`personas_nombre`, `personas_apellido`, `personas_nivel`) VALUES ('%s', '%s', %d);" % (nombre, apellido, nivel))
		cur.close()
	except mdb.Error, e: 
	    print "Error %d: %s" % (e.args[0],e.args[1])

def bajaPersona(con, id):
	"""Funcion que elimina una persona de la base de datos de personas."""
	cur = con.cursor()

	try:
		cur.execute("DELETE FROM personas  WHERE id=%d;" % (id))
		cur.close()
	except mdb.Error, e: 
	    print "Error %d: %s" % (e.args[0],e.args[1])

def altaTarjeta(con, codigo):
	"""Funcion que agrega una tarjeta a la base de datos de personas."""
	cur = con.cursor()

	try:
		cur.execute("INSERT INTO tarjetas (`tarjetas_codigo`) VALUES ('%s');" % (codigo))
		cur.close()
	except mdb.Error, e: 
	    print "Error %d: %s" % (e.args[0],e.args[1])

def bajaTarjeta(con, codigo):
	"""Funcion que agrega una tarjeta a la base de datos de personas."""
	cur = con.cursor()

	try:
		cur.execute("DELETE FROM tarjetas WHERE tarjetas_codigo='%s';" % (codigo))
		cur.close()
	except mdb.Error, e: 
	    print "Error %d: %s" % (e.args[0],e.args[1])

def modificarPersonaNivel(id, nivel):
	pass
	
# funciones de asignacion, desasignacion, bloqueo y desbloqueo de tarjetas.

def asignarTarjeta(con, codigo, id_per):
	"""Funcion que edita una fila en la base de datos de tarjtas y le asigna una persona a esta. Cambia el estado de la tarjeta."""
	cur = con.cursor()

	try:
		cur.execute("UPDATE tarjetas SET tarjetas_id_persona=%d, tarjetas_estado=1 WHERE tarjetas_codigo='%s';" % (id_per, codigo))
		cur.close()
	except mdb.Error, e: 
	    print "Error %d: %s" % (e.args[0],e.args[1])

def desasignarTarjeta(con, codigo):
	"""Funcion que edita una fila en la base de datos de tarjtas y elimina la asociacion de esta a una persona. Cambia el estado de la tarjeta."""
	cur = con.cursor()

	try:
		cur.execute("UPDATE tarjetas SET tarjetas_id_persona=NULL, tarjetas_estado=0 WHERE tarjetas_codigo='%s';" % (codigo))
		cur.close()
	except mdb.Error, e: 
	    print "Error %d: %s" % (e.args[0],e.args[1])

def bloquearTarjeta(con, codigo):
	"""Funcion que edita una fila en la base de datos de tarjtas y la bloquea. Cambia el estado de la tarjeta."""
	cur = con.cursor()

	try:
		cur.execute("UPDATE tarjetas SET tarjetas_estado=2 WHERE tarjetas_codigo='%s';" % (codigo))
		cur.close()
	except mdb.Error, e: 
	    print "Error %d: %s" % (e.args[0],e.args[1])

def desbloquearTarjeta(con, codigo):
	"""Funcion que edita una fila en la base de datos de tarjtas y la bloquea. Cambia el estado de la tarjeta."""
	cur = con.cursor()

	try:
		cur.execute("UPDATE tarjetas SET tarjetas_estado=1 WHERE tarjetas_codigo='%s' AND tarjetas_id_persona!= NULL;" % (codigo))
		cur.execute("UPDATE tarjetas SET tarjetas_estado=0 WHERE tarjetas_codigo='%s' AND tarjetas_id_persona= NULL;" % (codigo))
		cur.close()
	except mdb.Error, e: 
	    print "Error %d: %s" % (e.args[0],e.args[1])

#funciones de busqueda

def buscarTarjeta(con, codigo):
	cur = con.cursor(mdb.cursors.DictCursor)

	try:
		cur.execute("SELECT * FROM tarjetas WHERE tarjetas_codigo='%s';" % (codigo))
		data = cur.fetchone()
		cur.close()
		return data
	except mdb.Error, e: 
	    print "Error %d: %s" % (e.args[0],e.args[1])
	    logging.error("Error al buscar tarjeta. Error numero: %d", e.args[0])

def buscarTarjetas(con):
	cur = con.cursor(mdb.cursors.DictCursor)

	try:
		cur.execute("SELECT * FROM tarjetas ;")
		data = cur.fetchall()
		cur.close()
		return data
	except mdb.Error, e: 
	    print "Error %d: %s" % (e.args[0],e.args[1])

def buscarPersona(con, id):
	cur = con.cursor(mdb.cursors.DictCursor)

	try:
		cur.execute("SELECT * FROM personas WHERE personas_id=%d;" % (id))
		data = cur.fetchone()
		cur.close()
		return data
	except mdb.Error, e: 
	    print "Error %d: %s" % (e.args[0],e.args[1])
	    logging.error("Error al buscar persona. Error numero: %d", e.args[0])

def buscarPersonas(con):
	cur = con.cursor(mdb.cursors.DictCursor)

	try:
		cur.execute("SELECT * FROM personas;")
		data = cur.fetchall()
		cur.close()
		return data
	except mdb.Error, e: 
	    print "Error %d: %s" % (e.args[0],e.args[1])

#funciones de actualizacion de campos de fecha

def updateFechaTarjeta(con, codigo):
	cur = con.cursor()

	try:
		cur.execute("UPDATE tarjetas SET tarjetas_ultimo_acceso=NOW() WHERE tarjetas_codigo='%s';" % (codigo))
		cur.close()
	except mdb.Error, e: 
	    print "Error %d: %s" % (e.args[0],e.args[1])
	    logging.error("Error al actualizar fecha de tarjeta. Erro numero: %d.", e.args[0])


def updateFechaPersona(con, id):
	cur = con.cursor()

	try:
		cur.execute("UPDATE personas SET personas_ultimo_acceso=NOW() WHERE personas_id=%d;" % (id))
		cur.close()
	except mdb.Error, e: 
	    print "Error %d: %s" % (e.args[0],e.args[1])
	    logging.error("Error al actualizar fecha de persona. Erro numero: %d.", e.args[0])


def logIngreso(con, id, codigo, evento):
	cur = con.cursor()

	try:
		if evento == log_ingresos_eventos["ingreso"] or evento == log_ingresos_eventos["no autorizada"]:
			cur.execute("INSERT INTO `log_ingresos` (`log_ingresos_id_persona`, `log_ingresos_codigo`, `log_ingresos_evento`) VALUES (%d, '%s',%d);" % (id, codigo, evento))
		elif evento == log_ingresos_eventos["nueva"] or evento == log_ingresos_eventos["libre"] or evento == log_ingresos_eventos["bloqueada"]:
			cur.execute("INSERT INTO `log_ingresos` (`log_ingresos_codigo`, `log_ingresos_evento`) VALUES ('%s',%d);" % (codigo, evento))
		elif evento == log_ingresos_eventos["boton"]:
			cur.execute("INSERT INTO `log_ingresos` (`log_ingresos_evento`) VALUES (%d);" % (evento))
		cur.close()
	except mdb.Error, e: 
	    print "Error %d: %s" % (e.args[0],e.args[1])
	    logging.error("Error al insertar en el log de ingresos de la base de datos. Error numero: %d.", e.args[0])


def logSys(con, evento):
	cur = con.cursor()

	try:
		cur.execute("INSERT INTO log_sys(`log_sys_evento`) VALUES (%d);" % (evento))
		cur.close()
	except mdb.Error, e: 
	    print "Error %d: %s" % (e.args[0],e.args[1])
	    logging.error("Error al insertar en el log de la base de datos. Error numero: %d.", e.args[0])

def main():
	pass

if __name__ == '__main__':
	main()
