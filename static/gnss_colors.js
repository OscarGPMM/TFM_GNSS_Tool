// Colores compartidos por constelación GNSS, coherentes con la paleta oscura
// de la app (ver :root en templates/base.html). GP y GL se eligen bien
// separados en luminosidad, no solo en tono, para seguir siendo
// distinguibles en daltonismo rojo-verde.
const GNSS_CONST_COLORS = {
  GP: '#3DD6C8', // GPS - teal (color "signal" de la app)
  GA: '#7FA8FF', // Galileo - azul
  GB: '#E8A94C', // BeiDou - ámbar (color "caution" de la app)
  GL: '#E85D6B', // GLONASS - rojo coral, distinto en luminosidad del teal de GPS
};
