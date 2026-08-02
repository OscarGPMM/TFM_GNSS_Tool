
/*
Multiline comment
*/
let googleChartInstance = null;
let googleTableInstance = null;

function loadData(callback) {
  $.get("/api/data/const")
    .done(callback)
    .fail(function (error) {
      console.error("Error loading data:", error);
    });
}

const currentDate = new Date();
const currentDayOfMonth = currentDate.getDate();
const currentMonth = currentDate.getMonth(); // Be careful! January is 0, not 1
const currentYear = currentDate.getFullYear();

const dateString = currentDayOfMonth + "-" + (currentMonth + 1) + "-" + currentYear;

function sortMatrix(matrix) {
  if (!Array.isArray(matrix) || matrix.length === 0 || matrix[0].length !== 3) {
    return "Invalid input: Matrix must be a 2D array with 3 columns.";
  }

  const sortedMatrix = [];

  const categories = ["GP", "GA", "GL", "GB"];

  for (const category of categories) {
    for (const row of matrix) {
      if (row[0] === category) {
        sortedMatrix.push(row);
      }
    }
  }

  return sortedMatrix;
}

function drawBasic(data) {
  // Single line comment
  var total_data = JSON.parse(data);
  var data_array = total_data[0];


  for (let i = 0; i < data_array.length; i++) {
    if (data_array[i][0] == "GP") {
      data_array[i].push(GNSS_CONST_COLORS.GP)
    } else if (data_array[i][0] == "GA") {
      data_array[i].push(GNSS_CONST_COLORS.GA)
    } else if (data_array[i][0] == "GB") {
      data_array[i].push(GNSS_CONST_COLORS.GB)
    } else if (data_array[i][0] == "GL") {
      data_array[i].push(GNSS_CONST_COLORS.GL)
    }
  }
  data_array = sortMatrix(data_array);
  data_array = [['Constelación', 'Número de satélites', { role: 'style' }]].concat(data_array);

  var datap = google.visualization.arrayToDataTable(data_array);

  if (!googleChartInstance) {
    googleChartInstance = new google.visualization.ColumnChart(
      document.getElementById('chart_div'));
  }


  var options = {
    title: 'Constelación de los satélites a ' + dateString,
    subtitle: dateString,
    backgroundColor: '#131C2E',
    titleTextStyle: { color: '#E7ECF3' },
    hAxis: {
      title: 'Constelación',
      format: 'ID',
      textStyle: { color: '#E7ECF3' },
      titleTextStyle: { color: '#E7ECF3' },
      gridlines: { color: '#28344A' },
    },
    vAxis: {
      title: 'Número de satélites',
      textStyle: { color: '#E7ECF3' },
      titleTextStyle: { color: '#E7ECF3' },
      gridlines: { color: '#28344A' },
      viewWindow: {
        min: [0],
        max: [20]
      }
    },
    legend: { position: 'none', textStyle: { color: '#E7ECF3' } },
    width: 1200,
    height: 600

  };
  googleChartInstance.draw(datap, options);

}



function drawTable(income_data) {

  console.log(income_data);
  var total_data = JSON.parse(income_data);
  data_2 = total_data[1];
  console.log(data_2);
  var total = data_2[0];
  var GP = data_2[1];
  var GA = data_2[2];
  var GB = data_2[3];
  var GL = data_2[4];


  var data_T = new google.visualization.DataTable();

  data_T.addColumn('string', 'Constelación');
  data_T.addColumn('number', 'GDOP');
  data_T.addColumn('number', 'TDOP');
  data_T.addColumn('number', 'PDOP');
  data_T.addColumn('number', 'HDOP');
  data_T.addColumn('number', 'VDOP');


  data_T.addRows([
    ['Todas', total[0], total[1], total[2], total[3], total[4]],
    ['GPS', GP[0], GP[1], GP[2], GP[3], GP[4]],
    ['Galileo', GA[0], GA[1], GA[2], GA[3], GA[4]],
    ['BeiDou', GB[0], GB[1], GB[2], GB[3], GB[4]],
    ['Glonass', GL[0], GL[1], GL[2], GL[3], GL[4]]
  ]);

  if (!googleTableInstance) {
    googleTableInstance = new google.visualization.Table(document.getElementById('table_div'));
  }

  googleTableInstance.draw(data_T, { showRowNumber: true, width: '100%', height: '100%' });
}

function setupPage() {
  loadData(function (data) {
    drawBasic(data);
    drawTable(data);
  });
  setTimeout(setupPage, 2000);
}

google.charts.load('current', { 'packages': ['table'] });
google.charts.load('current', { packages: ['corechart', 'bar'] });
google.charts.setOnLoadCallback(setupPage);