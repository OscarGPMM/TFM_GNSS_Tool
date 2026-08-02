
let googleChartInstance = null;

function loadData(callback){
    $.get("/api/data/snr")
    .done(callback)
    .fail(function(error) {
        console.error("Error loading data:", error);
    });
}

acceptedBands = [];

function setAcceptedBands(list_bands){

  acceptedBands = [];

  list_bands.map(function(item){ acceptedBands.push(item); });

}
$(document).ready(function obteiningBands() {
  $("#submit").click(function() {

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

    console.log(list_bands);
    setAcceptedBands(list_bands);

});
});

function extractTwoColumns(matrix) {
  // Check if the matrix is not empty and has at least three columns
  if (matrix.length === 0 || matrix[0].length < 4) {
    console.error("Invalid matrix");
    return [];
  }

  // Extract the first and second columns (columns at index 0 and 1)
  const resultMatrix = matrix.map(row => [row[0], row[1]]);

  return resultMatrix;
}

function band_elevation_azimuth(matrix){
  if (!Array.isArray(matrix)) {
    return "Input must be a matrix (an array of arrays).";
  }

  if (matrix.length === 0) {
    return []; // Return empty matrix if input is empty
  }

  const result = matrix.map(row => {
    if (!Array.isArray(row)) {
      return "Invalid row: Rows must be arrays.";
    }
    if (row.length < 5) {
      return "Invalid row: Each row must have at least 5 columns.";
    }
    return row.slice(2, 5); // Slice from index 2 (third column) to index 5 (exclusive)
  });

  return result;
}

function construct_matrix_separation(matrix){
  var inside_matrix = [];
  var return_matrix = [];
  
  for(let i=0; i < matrix.length; i++){
    if(inside_matrix.includes(matrix[i][0])){
      for(let e=0; e < return_matrix.length; e++){
        if(return_matrix[e][0] == matrix[i][0]){
          return_matrix[e].push(matrix[i]);
        }
        
      }
    }
    else{
      return_matrix.push(matrix[i]);
      inside_matrix.push(matrix[i][0]);
    }
  }
  return return_matrix
}

function construct_matrix_separation(matrix){
  var inside_matrix = [];
  var return_matrix = [];
  
  for(let i=0; i < matrix.length; i++){
    if(inside_matrix.includes(matrix[i][0])){
      for(let e=0; e < return_matrix.length; e++){
        if(return_matrix[e][0][0] == matrix[i][0]){
          return_matrix[e].push(matrix[i]);
        }
        
      }
    }
    else{
      return_matrix.push([matrix[i]]);
      inside_matrix.push(matrix[i][0]);
    }
  }
return return_matrix;
}

function convertSpecificStringMatrix(matrix) {
  // Check if the matrix is not empty
  if (matrix.length === 0) {
    console.error("Invalid matrix");
    return [];
  }

  function separarUltimaColumna(matriz) {
    // Verificamos si la matriz tiene al menos una fila y una columna
    if (matriz.length === 0 || matriz[0].length === 0) {
      return { resto: [], columna: [] };
    }
  
    // Obtenemos el número de filas y columnas
    const numFilas = matriz.length;
    const numColumnas = matriz[0].length;

    // Creamos las matrices para almacenar el resultado
    const resto = [];
    const columna = [];
  
    // Iteramos sobre cada fila de la matriz original
    for (let i = 0; i < numFilas; i++) {
      // Agregamos los elementos de la fila (excepto el último) a la matriz 'resto'
      
      resto.push(matriz[i].slice(0, numColumnas - 1));
      resto[i][0] = matriz[i][0] + ' - ' + matriz[i][3];
      // Agregamos el último elemento de la fila a la matriz 'columna'
      columna.push(matriz[i][numColumnas - 1]);

    }
  
    // Retornamos un objeto con las dos matrices resultantes
    console.log(columna);
    console.log(resto);
    return [resto, columna];
    
  }
  function filterMatrix(matriz, validadora){
       var returnMatrix = [];
        for (let i = 0; i < matriz.length; i++){
          if (validadora.includes(matriz[i][matriz[i].length-3])){
          returnMatrix.push(matriz[i].slice(0,-2));
         }
       }
      return returnMatrix;
    }
var band;

matrix = filterMatrix(matrix, acceptedBands);



[matrix, band] = separarUltimaColumna(matrix);


  // Create a new matrix with converted specific string elements
matrix = matrix.map(row => row.map(element => (element === 'GP' ? GNSS_CONST_COLORS.GP : element)));
matrix = matrix.map(row => row.map(element => (element === 'GA' ? GNSS_CONST_COLORS.GA : element)));
matrix = matrix.map(row => row.map(element => (element === 'GB' ? GNSS_CONST_COLORS.GB : element)));
const convertedMatrix = matrix.map(row => row.map(element => (element === 'GL' ? GNSS_CONST_COLORS.GL : element)));

  return convertedMatrix;
}

function sortListOfListsByColor(listOfLists) {
  // 1. Input Validation: Check if it's a valid list of lists
  if (!Array.isArray(listOfLists) || listOfLists.length === 0 || !listOfLists.every(list => Array.isArray(list) && list.length === 3)) {
    return "Invalid input: Input must be a list of lists, where each inner list has 3 elements.";
  }

  // 2. Define the desired sort order
  const colorOrder = [GNSS_CONST_COLORS.GP, GNSS_CONST_COLORS.GA, GNSS_CONST_COLORS.GB, GNSS_CONST_COLORS.GL];

  // 3. Sort the list of lists using a custom sort function
  const sortedListOfLists = [...listOfLists].sort((a, b) => {
    const colorA = a[2];
    const colorB = b[2];

    const indexA = colorOrder.indexOf(colorA);
    const indexB = colorOrder.indexOf(colorB);

    // Handle cases where colors are not in the predefined order
    if (indexA === -1 && indexB === -1) {
      return 0; // Both unknown, keep original order
    } else if (indexA === -1) {
      return 1;  // a is unknown, put it after b
    } else if (indexB === -1) {
      return -1; // b is unknown, put it after a
    }

    return indexA - indexB; // Sort based on colorOrder index
  });

  return sortedListOfLists;
}

function drawBasic(data) {
        // Single line comment
        var full_data_array = JSON.parse(data);
        var data_array = [['PRN', 'SNR', { role: 'style'}, 'Banda', 'Elevación', 'Acimut']].concat(full_data_array);
        var dop_array = []
        data_array = convertSpecificStringMatrix(data_array);
        data_array = sortListOfListsByColor(data_array);
        data_array = [['PRN', 'SNR', { role: 'style'}]].concat(data_array);

        var datap = google.visualization.arrayToDataTable(data_array);

        if (!googleChartInstance) {
            googleChartInstance = new google.visualization.ColumnChart(
            document.getElementById('chart_div'));
        }

                /*
        Obtenining the time
        */
        const currentDate = new Date();

        const currentDayOfMonth = currentDate.getDate();
        const currentMonth = currentDate.getMonth(); // Be careful! January is 0, not 1
        const currentYear = currentDate.getFullYear();

        const dateString = currentDayOfMonth + "-" + (currentMonth + 1) + "-" + currentYear;


        var options = {
            title: 'SNR de los satélites visibles ' + dateString,
            subtitle: dateString,
            backgroundColor: '#131C2E',
            titleTextStyle: { color: '#E7ECF3' },
            hAxis: {
            title: 'PRN',
            format: 'ID',
            textStyle: { color: '#E7ECF3' },
            titleTextStyle: { color: '#E7ECF3' },
            gridlines: { color: '#28344A' },
            },
            vAxis: {
               title: 'SNR (dB-Hz)',
               textStyle: { color: '#E7ECF3' },
               titleTextStyle: { color: '#E7ECF3' },
               gridlines: { color: '#28344A' },
                viewWindow: {
                min: [0],
                max: [100]
               }
            },
            width: 1200,
            height: 600,
            legend: { position: "none" }

        };
        googleChartInstance.draw(datap, options);

}
function setupPage(){
    loadData(drawBasic);
    setTimeout(setupPage, 2000);
}
google.charts.load('current', {packages: ['corechart', 'bar']});
google.charts.setOnLoadCallback(setupPage);
