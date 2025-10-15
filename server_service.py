"""
Serviço Windows para o Servidor de Sincronização de Arquivos
"""
import win32serviceutil
import win32service
import win32event
import servicemanager
import sys
import os
import logging

# Adiciona o diretório do script ao path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from file_sync_server import FileSyncServer

class FileSyncServerService(win32serviceutil.ServiceFramework):
    _svc_name_ = "FileSyncServer"
    _svc_display_name_ = "Servidor de Sincronização de Arquivos"
    _svc_description_ = "Serviço que recebe e sincroniza arquivos do cliente de forma automática"
    
    def __init__(self, args):
        win32serviceutil.ServiceFramework.__init__(self, args)
        self.stop_event = win32event.CreateEvent(None, 0, 0, None)
        self.running = True
        self.server = None
    
    def SvcStop(self):
        """Para o serviço"""
        self.ReportServiceStatus(win32service.SERVICE_STOP_PENDING)
        win32event.SetEvent(self.stop_event)
        self.running = False
        logging.info("Serviço parando...")
    
    def SvcDoRun(self):
        """Executa o serviço"""
        servicemanager.LogMsg(
            servicemanager.EVENTLOG_INFORMATION_TYPE,
            servicemanager.PYS_SERVICE_STARTED,
            (self._svc_name_, '')
        )
        
        try:
            self.main()
        except Exception as e:
            servicemanager.LogErrorMsg(f"Erro no serviço: {e}")
            logging.error(f"Erro no serviço: {e}")
    
    def main(self):
        """Função principal do serviço"""
        try:
            # Muda para o diretório do script
            os.chdir(os.path.dirname(os.path.abspath(__file__)))
            
            # Inicia o servidor
            self.server = FileSyncServer()
            
            logging.info("Servidor de sincronização iniciado como serviço")
            
            # Executa em uma thread separada
            import threading
            server_thread = threading.Thread(target=self.server.start)
            server_thread.daemon = True
            server_thread.start()
            
            # Aguarda sinal de parada
            while self.running:
                rc = win32event.WaitForSingleObject(self.stop_event, 1000)
                if rc == win32event.WAIT_OBJECT_0:
                    break
            
            logging.info("Serviço encerrado")
            
        except Exception as e:
            logging.error(f"Erro fatal no serviço: {e}")
            raise

if __name__ == '__main__':
    if len(sys.argv) == 1:
        servicemanager.Initialize()
        servicemanager.PrepareToHostSingle(FileSyncServerService)
        servicemanager.StartServiceCtrlDispatcher()
    else:
        win32serviceutil.HandleCommandLine(FileSyncServerService)

