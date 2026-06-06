
function loadData(callback) {
    $.get("/api/data/error")
        .done(callback)
        .fail(function(error) {
            console.error("Error loading data:", error);
            // Handle the error appropriately, e.g., show an error message to the user.
        });
}

function drawChart(data) {

        var data_array = JSON.parse(data);
        // Update title and axis labels
        var options = {
            title: 'Error',
            hAxis: {title: 'Latitud', minValue: -5, maxValue: 5},
            vAxis: {title: 'Longitud', minValue: -5, maxValue: 5},
            legend: 'none',
            width: 1200,
            height: 600,
        };
        data_array = [[data_array[0],data_array[1]]]
        // Concatenate header and data arrays
        var data_array_with_headers = [['Latitud', 'Longitud']].concat(data_array);
        console.log(data_array_with_headers);

        // Create data table
        var dataTable = google.visualization.arrayToDataTable(data_array_with_headers);

        // Create ScatterChart
        var chart = new google.visualization.ScatterChart(document.getElementById('chart_div'));

        // Draw chart
        chart.draw(dataTable, options);

    };


function setupPage(){
    loadData(drawChart);
    setTimeout(setupPage, 2000);
}

google.charts.load('current', {'packages':['corechart']});
google.charts.setOnLoadCallback(setupPage);
