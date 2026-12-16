% Create the data matrix.
data = [0.8276,0.8051,0.8327,0.9622;
0.6129,0.6591,0.6622,0.8131;
0.3870,0.4399,0.4847,0.8396;];



% Create legend labels.
legendLabels = {'FedAvg','UDP-FL', 'Multi-Krum','BIT-FL' };

colors = [222 82 83;174 199 232;255 187 120; 152 223 138]; % Red, green, and blue, respectively.
colors = colors/255;
% Create the bar chart.
h = bar(data);

for i = 1:numel(h)
    h(i).FaceColor = colors(i, :);
end

% Configure the legend.
legend(legendLabels, 'Interpreter', 'latex','FontSize',10,'FontWeight','bold',Location=[0.74,0.78,0.1,0.1]);%Location=[0.75,0.75,0.1,0.1]

xticklabels({'0\rightarrow1', '8\rightarrow2', '4\rightarrow9'});
% Set the X-axis ticks and labels.
set(gca, 'FontSize', 13,  'XTick', 1:3, 'FontName', 'Times New Roman');

% Set the Y-axis tick range and spacing.
ylim([0 1.11]); % Adjust the limits as needed.
yticks(0:0.2:1); % Adjust the tick spacing as needed.

% Add the title and labels.

ylabel('Recall', 'FontName', 'Times New Roman');

% Display the figure.
grid off;
exportgraphics(gca, './image/recall.pdf', 'ContentType', 'vector', 'BackgroundColor', 'none');
