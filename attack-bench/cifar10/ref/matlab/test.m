data = [1 5 8; 2 8 10; 3 12 14; 4 6 7; 5 10 11]; % Two-dimensional matrix, with each column representing a group.

% Draw a grouped bar chart and name each group.
bar(data, 'grouped');
xlabel('X-axis label'); % Set the X-axis label.
ylabel('Y-axis label'); % Set the Y-axis label.
title('Grouped Bar Chart'); % Set the chart title.

% Add a legend label for each group.
legend('Group 1', 'Group 2', 'Group 3');