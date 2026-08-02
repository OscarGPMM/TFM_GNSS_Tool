
let googleChartInstance = null;

function loadData(callback) {
    $.get("/api/data/snr_evolution")
        .done(callback)
        .fail(function(error) {
            console.error("Error loading data:", error);
        });
}

acceptedBands = [];

function convertRowsToLines(listOfLists) {
  const numRows = listOfLists.length;
  const numCols = listOfLists[0].length;

  const lines = [];
  for (let col = 0; col < numCols; col++) {
    const line = [];
    for (let row = 0; row < numRows; row++) {
      line.push(listOfLists[row][col]);
    }
    lines.push(line);
  }
  return lines;
}

function setAcceptedBands(list_bands){

acceptedBands = [];

list_bands.map(function(item){ acceptedBands.push(item); });

}

function filerColumns(list, validator){
  var newm = [];
  
  for(let n = 0; n < list.length; n++){
    newm.push([])
    for(let i = 0; i < list[n].length; i++){
      if(validator.includes(list[0][i])){
        newm[n].push(list[n][i])
      
      }
    }
  }
return newm
}

$(document).ready(function obteiningBands() {
$("#submit1").click(function() {
  
  acceptedBands = [];
  var list_bands = [];

  if ($("#CheckGalileoE1").is(":checked")) {
    list_bands.push('E1')
  }
  if ($("#CheckGalileoE5").is(":checked")) {
    list_bands.push('E5')
  }
  if ($("#CheckGalileoE6").is(":checked")) {
    list_bands.push('E6')
  }
  if ($("#CheckGalileoOther").is(":checked")) {
    list_bands.push('EO')
  }
  if ($("#CheckGPSL1").is(":checked")) {
    list_bands.push('L1')
  }
  if ($("#CheckGPSL2").is(":checked")) {
    list_bands.push('L2')
  }
  if ($("#CheckGPSL5").is(":checked")) {
    list_bands.push('L5')
  }
  if ($("#CheckGPSOther").is(":checked")) {
    list_bands.push('LO')
  }
  if ($("#CheckBeidouB1").is(":checked")) {
    list_bands.push('B1')
  }
  if ($("#CheckBeidouB2").is(":checked")) {
    list_bands.push('B2')
  }
  if ($("#CheckBeidouB3").is(":checked")) {
    list_bands.push('B3')
  }
  if ($("#CheckBeidouOther").is(":checked")) {
    list_bands.push('BO')
  }
  if ($("#CheckGlonassG1").is(":checked")) {
    list_bands.push('G1')
  }
  if ($("#CheckGlonassG2").is(":checked")) {
    list_bands.push('G2')
  }
  if ($("#CheckGlonassG3").is(":checked")) {
    list_bands.push('G3')
  }
  if ($("#CheckGlonassOther").is(":checked")) {
    list_bands.push('GO')
  }
  if (list_bands.length != 0){
    list_bands.push('Time')
  } 

  setAcceptedBands(list_bands);

});
});

function drawChart(data) {
  var full_data_array = JSON.parse(data);

  [[[list_gps_L1, list_gps_L2, list_gps_L5, list_gps_other], [list_galileo_E1, list_galileo_E5, list_galileo_E6, list_galileo_other], [list_glonass_G1, list_glonass_G2, list_glonass_G3, list_glonass_other], [list_beidou_B1, list_beidou_B2, list_beidou_B3, list_beidou_other]], time_list] = full_data_array;

  full_array_sorted = convertRowsToLines([time_list, list_gps_L1, list_gps_L2, list_gps_L5, list_gps_other, list_galileo_E1, list_galileo_E5, list_galileo_E6, list_galileo_other, list_glonass_G1, list_glonass_G2, list_glonass_G3, list_glonass_other, list_beidou_B1, list_beidou_B2, list_beidou_B3, list_beidou_other]);
  console.log(time_list)
  Headers_list = [['Time','L1', 'L2', 'L5', 'LO', 'E1', 'E5', 'E6', 'EO', 'G1', 'G2', 'G3', 'GO', 'B1', 'B2', 'B3', 'BO']]
  var data_array = Headers_list.concat(full_array_sorted);
  data_array = filerColumns(data_array, acceptedBands);
  var datap = google.visualization.arrayToDataTable(data_array);

  var options = {
    backgroundColor: '#131C2E',
    titleTextStyle: { color: '#E7ECF3' },
    hAxis: {
      title: 'Tiempo',
      textStyle: { color: '#E7ECF3' },
      titleTextStyle: { color: '#E7ECF3' },
      gridlines: { color: '#28344A' },
    },
    vAxis: {
      title: 'Media de SNR (dB-Hz)',
      textStyle: { color: '#E7ECF3' },
      titleTextStyle: { color: '#E7ECF3' },
      gridlines: { color: '#28344A' },
      viewWindow: {
          min: 0
      },
    },
    legend: { textStyle: { color: '#E7ECF3' } },
    width: 1200,
    height: 600
  };

    if (!googleChartInstance) {
        googleChartInstance = new google.visualization.LineChart(document.getElementById('chart_div'));
    }
    googleChartInstance.draw(datap, options);

    };

function setupPage(){
    loadData(drawChart);
    setTimeout(setupPage, 2000);
};

google.charts.load('current', {'packages':['corechart']});
google.charts.setOnLoadCallback(setupPage);
