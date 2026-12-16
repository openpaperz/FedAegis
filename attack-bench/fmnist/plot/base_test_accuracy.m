x = 10:10:200;
my = [64.02, 69.12, 70.85, 71.76, 72.56, 73.12, 73.42, 74.26, 74.92, 75.09, 75.33, 75.42, 76.02, 76.41, 76.67, 76.89, 77.02, 77.37, 77.62, 77.96];
my=my/100;

avg = [61.42, 66.80, 69.11, 70.24, 70.74, 71.44, 72.04, 72.46, 72.87, 73.27, 73.56, 73.97, 74.28, 74.45, 74.51, 74.66, 74.78, 75.00, 75.40, 75.53];
avg = avg/100;

krum = [62.89, 67.60, 69.86, 70.87, 71.68, 72.31, 72.58, 73.31, 73.56, 73.91, 74.08, 74.35, 74.78, 74.96, 75.30, 75.42, 75.60, 75.65, 75.91, 76.05];
krum = krum /100;

user = [63.45, 68.28, 69.95, 70.93, 71.51, 72.31, 72.81, 73.33, 73.63, 74.17, 74.47, 74.56, 74.85, 75.24, 75.34, 75.19, 75.67, 75.90, 76.28, 76.24];
user = user/100;

colors = [
0  114  189;
237  177   32;
119  172   48;
217   83   25;];
colors = colors/255;
mc = colors(4, :); % myagg
kc = colors(3, :); % krum
uc = colors(2, :); % udp
ac = colors(1, :); % avg

% mc = [62, 107, 7] / 255;
% kc = [237, 177, 32] / 255;
% uc = [126, 47, 142] / 255;
% ac = [217, 83, 25] / 255;

% Create a new figure.
% figure;

% Set the figure aspect ratio, for example 16:9.
desiredAspectRatio = 7.7/6;
width = 6; % Set the figure width.
height = width / desiredAspectRatio; % Calculate the height from the aspect ratio.
set(gcf, 'Position', [100, 100, width * 100, height * 100]); % Set the figure window position and size.

% Plot four lines, set their colors, styles, and widths, and add labels.
plot(x, my, '-', 'Marker', '^', 'Color', mc, 'LineWidth', 1.5, 'DisplayName', 'FedAegis');
hold on; % Keep the current plot to add more lines.

plot(x, krum, '-.', 'Marker', 'v', 'Color', kc, 'LineWidth', 1.5, 'DisplayName', 'Multi-Krum');
plot(x, user, ':', 'Marker', 'o', 'Color', uc, 'LineWidth', 1.5, 'DisplayName', 'UDP-FL');
plot(x, avg, '--', 'Marker', 's', 'Color', ac, 'LineWidth', 1.5, 'DisplayName', 'FedAvg');

legend('Location', 'southeast', 'FontWeight', 'bold');

set(gca, 'FontSize', 28, 'Fontname', 'Times New Roman', 'FontWeight', 'bold');

xlabel('Number of Training Rounds', 'FontWeight', 'bold');
ylabel('Test Accuracy', 'FontWeight', 'bold');
xlim([22, 205]); % Set the axis limits.
xticks(25:25:205); % Set the tick positions.
ylim([0.65, 0.8]); % Set the Y-axis limits.
yticks(0.65:0.05:0.8); % Set the tick positions.

%set(gcf, 'PaperPosition', );%Set the figure position.
%set(gcf, 'PaperSize', [15 15])
exportgraphics(gcf, './image/fmnist_base_test_accuracy.pdf', 'ContentType', 'vector', 'BackgroundColor', 'none');
hold off;
