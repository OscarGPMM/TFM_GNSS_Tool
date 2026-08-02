
/*
Multiline comment
*/
let googleChartInstance = null;

function loadData(callback){
    $.get("/api/data/const_h")
    .done(callback)
    .fail(function(error) {
        console.error("Error loading data:", error);
    });
}

/*

function formatUTCtoStandard(utcInSeconds) {
  // Convert UTC time in seconds to milliseconds
  const utcMilliseconds = utcInSeconds * 1000;

  // Create a Date object using UTC time
  const utcDate = new Date(utcMilliseconds);

  // Get individual components of the date and time
  const year = utcDate.getUTCFullYear();
  const month = utcDate.getUTCMonth() + 1; // Months are zero-based
  const day = utcDate.getUTCDate();
  const hours = utcDate.getUTCHours();
  const minutes = utcDate.getUTCMinutes();
  const seconds = utcDate.getUTCSeconds();

  // Format the date and time in standard format
  var standardFormat = [hours,minutes,seconds];

  return standardFormat;
}
/*
Obtenining the time
*/
const currentDate = new Date();

const currentDayOfMonth = currentDate.getDate();
const currentMonth = currentDate.getMonth(); // Be careful! January is 0, not 1
const currentYear = currentDate.getFullYear();

const dateString = currentDayOfMonth + "-" + (currentMonth + 1) + "-" + currentYear;


function drawLineColors(data) {

          var full_data_array = JSON.parse(data);
/*
          function secondsToUTC(s){
          // Calculate milliseconds in a year
          const minute = 1000 * 60;
          const hour = minute * 60;
          const day = hour * 24;
          const year = day * 365.25;

          // Divide Time with a year
          let years = Math.round(s / year);
          s = s - years*year;
          let days = Math.round(s / day);
          s = s - days*day;
          let hours = Math.round(s / hour);
          s = s - hours*hour;
          let minutos = Math.round(s / minute);
          s = s - minutos*minute
          
          return [hours, minutos, s]
          }

          for (let i = 0; i < full_data_array.length; i++){
            full_data_array[i][0] = secondsToUTC(full_data_array[i][0])
          }
*/
          var data_array = [['Tiempo', 'GPS', 'Galileo','BeiDou', 'Glonass']].concat(full_data_array);
          var datap = google.visualization.arrayToDataTable(data_array);

          console.log(full_data_array[1])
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
              title: 'Número de satélites por constelación',
              textStyle: { color: '#E7ECF3' },
              titleTextStyle: { color: '#E7ECF3' },
              gridlines: { color: '#28344A' },
              viewWindow: {
                  min: 0
              },

            },
            legend: { textStyle: { color: '#E7ECF3' } },
            width: 1200,
            height: 600,
            colors: [GNSS_CONST_COLORS.GP, GNSS_CONST_COLORS.GA, GNSS_CONST_COLORS.GB, GNSS_CONST_COLORS.GL]
          };

          if (!googleChartInstance) {
              googleChartInstance = new google.visualization.LineChart(document.getElementById('chart_div'));
          }
          googleChartInstance.draw(datap, options);

    }

function setupPage(){
  loadData(drawLineColors);
  setTimeout(setupPage, 2000);
  }
google.charts.load('current', {packages: ['corechart', 'line']});
google.charts.setOnLoadCallback(setupPage);