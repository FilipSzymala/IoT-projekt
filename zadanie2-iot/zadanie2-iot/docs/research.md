# Źródła

- [Angular: zgodność wersji](https://angular.dev/reference/versions). Panel używa Angular 21.2, Node 22 i TypeScript 5.9. `package-lock.json` zapisuje wersje zależności.
- [Angular: przewodnik stylu](https://angular.dev/style-guide). Panel ma jeden komponent z osobnym szablonem i stylami. Statusy mają etykiety tekstowe i nie wymagają rozróżniania kolorów.
- [Eclipse Paho: klient MQTT](https://eclipse.dev/paho/clients/python/docs/). Python używa callbacków `VERSION2` oraz automatycznie wznawia połączenie.
- [Mosquitto: konfiguracja](https://mosquitto.org/man/mosquitto-conf-5.html). Broker nasłuchuje w sieci Compose, a dostęp z hosta prowadzi do panelu przez Nginx.
- [Docker Compose: kolejność uruchamiania](https://docs.docker.com/compose/how-tos/startup-order/). Compose czeka na gotowość brokera i bieżący pomiar przed uruchomieniem panelu.
