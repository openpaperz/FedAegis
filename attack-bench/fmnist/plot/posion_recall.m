% Create the data matrix for label mappings 0->1, 8->2, and 4->6.


data = [0.6790,0.5930,0.6820,0.7730;
0.7520,0.6480,0.7720,0.8580;
0.3520,0.1950,0.4030,0.6860;];


% Create legend labels.
legendLabels = {'FedAvg','UDP-FL', 'Multi-Krum','FedAegis' };

% colors = [222 82 83;174 199 232;255 187 120; 152 223 138]; % Red, green, and blue, respectively.
colors = [
0  114  189;
237  177   32;
119  172   48;
217   83   25;];
colors = colors/255;
% Create the bar chart.
h = bar(data);

for i = 1:numel(h)
    h(i).FaceColor = colors(i, :);
end

% Configure the legend.
legend(legendLabels, 'FontWeight','bold', 'Location', 'northwest', 'NumColumns', 2);
%Location=[0.74,0.78,0.1,0.1]);%Location=[0.75,0.75,0.1,0.1]

xticklabels({'t-shirt \rightarrow\newline trouser', 'bag \rightarrow\newline pullover', 'coat \rightarrow\newline shirt'});
% Set the X-axis ticks and labels.
set(gca, 'FontSize', 24, 'XTick', 1:3, 'FontName', 'Times New Roman', 'FontWeight', 'bold');

% Set the Y-axis tick range and spacing.
ylim([0 1.11]); % Adjust the limits as needed.
yticks(0:0.2:1); % Adjust the tick spacing as needed.

% Add the title and labels.

ylabel('Recall Rate', 'FontName', 'Times New Roman', 'FontWeight', 'bold');

% Display the figure.
grid off;
exportgraphics(gca, './image/fmnist_recall.pdf', 'ContentType', 'vector', 'BackgroundColor', 'none');
