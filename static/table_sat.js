
function loadData(callback) {
    $.get("/api/data/snr", callback)
    .done(callback)
    .fail(function(error) {
        console.error("Error loading data:", error);
        // Handle the error appropriately, e.g., show an error message to the user.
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
        var data_array = JSON.parse(data);
        satData = data_array.map(element => new SatClass(element));
        drawTable(satData);

}

function loadTableData(satellites) {
    const tableBody = document.getElementById('tableData');
    let dataHtml = '';

    for (let sat of satellites) {
        dataHtml += `<tr><td>${sat.PRN}</td><td data-column="const">${sat.const}</td><td data-column="snr">${sat.snr}</td><td data-column="band">${sat.band}</td><td data-column="Elevation">${sat.elevation}</td><td data-column="Azimuth">${sat.azimuth}</td></tr>`;
    }
    tableBody.innerHTML = dataHtml;

    // Add event listeners to the table headers for sorting
    const headers = document.querySelectorAll('#tableData th');
    headers.forEach(header => {
        header.addEventListener('click', () => {
            const columnName = header.getAttribute('data-column');
            sortColumn(columnName);
        });
    });
}

function drawTable(satellites) {
  var data = new google.visualization.DataTable();

  data.addColumn('string', 'PRN');
  data.addColumn('string', 'Constelación');
  data.addColumn('number', 'SNR');
  data.addColumn('string', 'Banda');
  data.addColumn('number', 'Elevación');
  data.addColumn('number', 'Acimut');

  for (let sat of satellites) {

    if (sat.const == 'GP') {
        sat.const = 'GPS';
        }
    else if (sat.const == 'GA'){
        sat.const = 'Galileo';
    }
    else if (sat.const == 'GB'){
        sat.const = 'BeiDou';
    }    
    else if (sat.const == 'GL'){
        sat.const = 'Glonass';
    }
    }

  for (let sat of satellites) {

    data.addRow([sat.PRN, sat.const, sat.snr, sat.band, sat.elevation, sat.azimuth]);
  }
  var table = new google.visualization.Table(document.getElementById('table_div'));

  var options = {
    showRowNumber: true,
     width: '100%', 
     height: '100%',
    cssClassNames: {
      tableCell: 'centered-cell' // Apply this class to all cells
    }
  };

  table.draw(data,options);
}

function setupPage(){

    loadData(matrixCreator);
    setTimeout(setupPage, 2000);
    }

google.charts.load('current', {'packages':['table']});
google.charts.setOnLoadCallback(setupPage);

