
// Definimos la variable fuera para mantener la instancia global
let googleTableInstance = null;

function loadData(callback) {
    // Corregido: Quitamos el callback de la firma de $.get para que solo actúe el .done
    $.get("/api/data/snr")
    .done(function(data) {
        callback(data);
    })
    .fail(function(error) {
        console.error("Error loading data:", error);
    });
}

class SatClass {
    constructor(element) {
        this.PRN = element[0];
        this.const = element[2];
        this.snr = element[1];
        this.band = element[3];
        this.elevation = element[4];
        this.azimuth = element[5];
    }
}

function matrixCreator(data) {
    // Si data ya viene parseado como objeto/array por jQuery, lo usamos, si no, hacemos el parse
    var data_array = (typeof data === 'string') ? JSON.parse(data) : data;
    var satData = data_array.map(element => new SatClass(element));
    drawTable(satData);
}

function drawTable(satellites) {
  var data = new google.visualization.DataTable();

  data.addColumn('string', 'PRN');
  data.addColumn('string', 'Constelación');
  data.addColumn('number', 'SNR (dB-Hz)');
  data.addColumn('string', 'Banda');
  data.addColumn('number', 'Elevación (°)');
  data.addColumn('number', 'Acimut (°)');

  // Mapeo de constelaciones GNSS
  const constMap = {
      'GP': 'GPS',
      'GA': 'Galileo',
      'GB': 'BeiDou',
      'GL': 'Glonass'
  };

  for (let sat of satellites) {
      if (constMap[sat.const]) {
          sat.const = constMap[sat.const];
      }
      data.addRow([sat.PRN, sat.const, sat.snr, sat.band, sat.elevation, sat.azimuth]);
  }

  // REUTILIZACIÓN DE LA INSTANCIA: 
  // Si la tabla no existe en memoria, la creamos. Si ya existe, no tocamos el DOM.
  if (!googleTableInstance) {
      googleTableInstance = new google.visualization.Table(document.getElementById('table_div'));
  }

  var options = {
    showRowNumber: true,
    width: '100%', 
    height: '100%',
    cssClassNames: {
      tableCell: 'centered-cell'
    }
  };

  // Redibuja los datos sobre el contenedor estático sin alterar el scroll
  googleTableInstance.draw(data, options);
}

function setupPage(){
    loadData(matrixCreator);
    // Cambiado a setTimeout para asegurar que la siguiente petición 
    // ocurra exactamente 2 segundos después de que termine la actual.
    setTimeout(setupPage, 2000);
}

google.charts.load('current', {'packages':['table']});
google.charts.setOnLoadCallback(setupPage);